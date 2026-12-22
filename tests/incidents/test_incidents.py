"""incident-core service scenarios IC-T01..IC-T13 (modules/incident-core/tests.md)."""
import threading

import pytest

from incidentflow.access.service import NotAllowed
from incidentflow.db import connect
from incidentflow.incidents import domain
from incidentflow.incidents.domain import LeadTaken, TransitionError, ValidationError
from incidentflow.incidents.service import IncidentService
from incidentflow.timeline import service as timeline


@pytest.fixture
def svc(conn, clock):
    return IncidentService(conn, now=clock)


def events(conn, incident_id):
    return timeline.list_entries(conn, incident_id)


def declared(svc, team, **kw):
    return svc.declare(team["riya"], kw.pop("title", "Checkout down"), kw.pop("severity", "Sev2"), **kw)


# IC-T01
def test_declare_saves_incident_and_event(svc, conn, team):
    iid = declared(svc, team, affected_service="payments", impact="No orders")
    i = svc.get(iid)
    assert (i.title, i.severity, i.status) == ("Checkout down", "Sev2", "investigating")
    assert (i.declared_by_name, i.affected_service, i.impact) == ("Riya", "payments", "No orders")
    ev = events(conn, iid)
    assert [e.event_type for e in ev] == ["declared"] and ev[0].actor_name == "Riya"
    assert ev[0].occurred_at == i.declared_at


# IC-T02
@pytest.mark.parametrize("title,sev", [("", "Sev2"), ("   ", "Sev2"), ("ok", "Sev4"), ("ok", ""), ("x" * 201, "Sev1")])
def test_declare_rejects_bad_input(svc, conn, team, title, sev):
    with pytest.raises(ValidationError):
        svc.declare(team["riya"], title, sev)
    assert conn.execute("SELECT count(*) FROM incident").fetchone()[0] == 0
    assert conn.execute("SELECT count(*) FROM timeline_event").fetchone()[0] == 0


# IC-T03
def test_change_severity_records_old_and_new(svc, conn, team):
    iid = declared(svc, team)
    assert svc.change_severity(team["omar"], iid, "Sev1") is True
    assert svc.get(iid).severity == "Sev1"
    last = events(conn, iid)[-1]
    assert (last.event_type, last.payload) == ("severity_changed", {"old": "Sev2", "new": "Sev1"})
    assert svc.change_severity(team["omar"], iid, "Sev1") is False and len(events(conn, iid)) == 2
    with pytest.raises(ValidationError):
        svc.change_severity(team["omar"], iid, "Sev9")


# IC-T04
def test_edit_details_records_changes_only(svc, conn, team):
    iid = declared(svc, team)
    assert svc.edit_details(team["riya"], iid, "search", "slow") is True
    i = svc.get(iid)
    assert (i.affected_service, i.impact) == ("search", "slow")
    assert events(conn, iid)[-1].event_type == "details_changed"
    assert svc.edit_details(team["riya"], iid, "search", "slow") is False
    assert len(events(conn, iid)) == 2


ALLOWED = [(a, b) for a, bs in domain.TRANSITIONS.items() for b in bs]
DISALLOWED = [(a, b) for a in domain.STATUSES for b in domain.STATUSES if b not in domain.TRANSITIONS[a]]


def put_in_status(svc, team, iid, status):
    path = {"investigating": [], "mitigating": ["mitigating"], "resolved": ["resolved"],
            "closed": ["resolved", "closed"]}[status]
    for s in path:
        svc.change_status(team["riya"], iid, s)


# IC-T05
@pytest.mark.parametrize("old,new", ALLOWED)
def test_allowed_transitions(svc, conn, team, old, new):
    iid = declared(svc, team)
    put_in_status(svc, team, iid, old)
    n = len(events(conn, iid))
    assert svc.change_status(team["omar"], iid, new) is True
    assert svc.get(iid).status == new and len(events(conn, iid)) == n + 1


# IC-T06
@pytest.mark.parametrize("old,new", DISALLOWED)
def test_disallowed_transitions(svc, conn, team, old, new):
    iid = declared(svc, team)
    put_in_status(svc, team, iid, old)
    n = len(events(conn, iid))
    with pytest.raises(TransitionError) as e:
        svc.change_status(team["riya"], iid, new)
    assert e.value.current == old and svc.get(iid).status == old and len(events(conn, iid)) == n


# IC-T07
def test_resolve_reopen_resolve_keeps_all_history(svc, conn, team):
    iid = declared(svc, team)
    for s in ("resolved", "investigating", "resolved"):
        svc.change_status(team["riya"], iid, s)
    assert [e.event_type for e in events(conn, iid)] == [
        "declared", "status_changed", "reopened", "status_changed"]
    assert events(conn, iid)[2].payload == {"old": "resolved", "new": "investigating"}


# IC-T08
def test_two_simultaneous_lead_claims_one_wins(db_path, team, clock):
    iid = declared(IncidentService(connect(db_path), now=clock), team)
    barrier, results = threading.Barrier(2), {}

    def claim(who):
        c = connect(db_path)
        s = IncidentService(c, now=clock)
        barrier.wait()
        try:
            s.claim_lead(team[who], iid)
            results[who] = "won"
        except LeadTaken as e:
            results[who] = ("lost", e.lead_name)
        finally:
            c.close()

    ts = [threading.Thread(target=claim, args=(w,)) for w in ("riya", "omar")]
    [t.start() for t in ts]; [t.join() for t in ts]
    winners = [w for w, r in results.items() if r == "won"]
    losers = [r for r in results.values() if r != "won"]
    assert len(winners) == 1 and len(losers) == 1
    assert losers[0][1] == team[winners[0]].name
    c = connect(db_path)
    assert sum(e.event_type == "lead_changed" for e in events(c, iid)) == 1
    c.close()


# IC-T09
def test_reassign_and_clear_lead(svc, conn, team):
    iid = declared(svc, team)
    svc.claim_lead(team["riya"], iid)
    assert svc.reassign_lead(team["omar"], iid, team["omar"].id) is True
    assert svc.get(iid).lead_name == "Omar"
    assert events(conn, iid)[-1].payload["old"] == "Riya"
    assert svc.reassign_lead(team["omar"], iid, None) is True and svc.get(iid).lead_name is None
    with pytest.raises(ValidationError):
        svc.reassign_lead(team["omar"], iid, team["sam"].id)      # not a responder
    with pytest.raises(ValidationError):
        svc.reassign_lead(team["omar"], iid, 9999)                # unknown person


# IC-T10: closing works without a review; open actions are untouched (the action half is AC-T13 in tests/actions)
def test_close_without_review(svc, conn, team):
    iid = declared(svc, team)
    put_in_status(svc, team, iid, "closed")
    assert svc.get(iid).status == "closed"
    assert conn.execute("SELECT count(*) FROM review").fetchone()[0] == 0   # closing never creates a review (EC-008)


# IC-T11
def test_non_responder_cannot_change_but_can_read(svc, team):
    iid = declared(svc, team)
    sam = team["sam"]
    for op in (lambda: svc.declare(sam, "x", "Sev1"), lambda: svc.change_severity(sam, iid, "Sev1"),
               lambda: svc.edit_details(sam, iid, "a", "b"), lambda: svc.change_status(sam, iid, "resolved"),
               lambda: svc.claim_lead(sam, iid), lambda: svc.reassign_lead(sam, iid, None),
               lambda: svc.declare(None, "x", "Sev1")):
        with pytest.raises(NotAllowed):
            op()
    assert svc.get(iid).severity == "Sev2" and len(svc.list_all()) == 1


# IC-T12
def test_timeline_failure_rolls_back_the_change(svc, conn, team, monkeypatch):
    iid = declared(svc, team)

    def boom(*a, **k):
        raise timeline.RecordError("disk full")
    monkeypatch.setattr(timeline, "record", boom)
    for op in (lambda: svc.change_severity(team["riya"], iid, "Sev1"),
               lambda: svc.change_status(team["riya"], iid, "mitigating"),
               lambda: svc.claim_lead(team["riya"], iid),
               lambda: svc.declare(team["riya"], "second", "Sev3")):
        with pytest.raises(timeline.RecordError):
            op()
    i = svc.get(iid)
    assert (i.severity, i.status, i.lead_name) == ("Sev2", "investigating", None)
    assert len(svc.list_all()) == 1 and len(events(conn, iid)) == 1


# IC-T13
def test_two_simultaneous_severity_changes_record_true_old_values(db_path, team, clock):
    c0 = connect(db_path)
    iid = declared(IncidentService(c0, now=clock), team)
    barrier = threading.Barrier(2)

    def change(who, sev):
        c = connect(db_path)
        s = IncidentService(c, now=clock)
        barrier.wait()
        s.change_severity(team[who], iid, sev)
        c.close()

    ts = [threading.Thread(target=change, args=a) for a in (("riya", "Sev1"), ("omar", "Sev3"))]
    [t.start() for t in ts]; [t.join() for t in ts]
    ev = [e for e in events(c0, iid) if e.event_type == "severity_changed"]
    assert len(ev) == 2
    assert ev[0].payload["old"] == "Sev2" and ev[1].payload["old"] == ev[0].payload["new"]
    assert IncidentService(c0).get(iid).severity == ev[1].payload["new"]
    c0.close()
