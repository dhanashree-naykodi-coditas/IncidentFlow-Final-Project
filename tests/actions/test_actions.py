"""actions service scenarios AC-T01..AC-T17, AC-T21, AC-T22 (modules/actions/tests.md)."""
import threading
from datetime import date

import pytest

from incidentflow.access import admin, repository as people
from incidentflow.access.service import NotAllowed
from incidentflow.actions import domain, repository as action_repo
from incidentflow.actions.domain import NotFound, OwnerTaken, ValidationError
from incidentflow.actions.service import ActionService, get_action, list_for_incident, open_for_incident
from incidentflow.db import connect
from incidentflow.incidents.service import IncidentService
from incidentflow.timeline import service as tl


@pytest.fixture
def svc(conn, clock):
    return ActionService(conn, now=clock)


@pytest.fixture
def inc(conn, team, clock):
    return IncidentService(conn, now=clock).declare(team["riya"], "Checkout down", "Sev2")


def events(conn, incident_id, kind=None):
    return [e for e in tl.list_entries(conn, incident_id) if kind is None or e.event_type == kind]


def count(conn, table):
    return conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]


def close(conn, team, clock, iid):
    s = IncidentService(conn, now=clock)
    s.change_status(team["riya"], iid, "resolved")
    s.change_status(team["riya"], iid, "closed")


# AC-T01
def test_create_with_owner_and_due_date(svc, conn, team, inc):
    aid = svc.create_action(team["riya"], inc, "  Restore the backup  ", "2026-12-31")
    a = svc.get(aid)
    assert (a.title, a.status, a.owner_name, a.due_date, a.created_by_name) == (
        "Restore the backup", "open", "Riya", "2026-12-31", "Riya")
    e = events(conn, inc, "action_created")
    assert len(e) == 1 and e[0].actor_name == "Riya"
    assert e[0].payload == {"action_id": aid, "title": "Restore the backup", "owner": "Riya",
                            "owner_id": team["riya"].id, "due_date": "2026-12-31"}


# AC-T02
def test_create_without_owner_or_due_date(svc, conn, team, inc):
    aid = svc.create_action(team["riya"], inc, "Check the queue", owner_me=False)
    a = svc.get(aid)
    assert (a.owner_name, a.owner_person_id, a.due_date) == (None, None, None)
    p = events(conn, inc, "action_created")[0].payload
    assert p["owner"] is None and p["due_date"] is None


# AC-T03
@pytest.mark.parametrize("title,ok", [("", False), ("   ", False), ("x" * 201, False), ("x" * 200, True)])
def test_title_rules(svc, conn, team, inc, title, ok):
    if ok:
        svc.create_action(team["riya"], inc, title)
        return
    with pytest.raises(ValidationError, match="title"):
        svc.create_action(team["riya"], inc, title)
    assert count(conn, "action") == 0 and events(conn, inc, "action_created") == []


# AC-T04
@pytest.mark.parametrize("due", ["2026-02-30", "31/12/2026", "20261231", "2026-1-5", "tomorrow"])
def test_bad_due_dates_rejected(svc, conn, team, inc, due):
    with pytest.raises(ValidationError, match="due date"):
        svc.create_action(team["riya"], inc, "x", due)
    assert count(conn, "action") == 0


@pytest.mark.parametrize("due", ["", "  ", None])
def test_empty_due_date_means_none(svc, team, inc, due):
    assert svc.get(svc.create_action(team["riya"], inc, "x", due)).due_date is None


# AC-T05
def test_create_on_unknown_incident(svc, conn, team):
    with pytest.raises(NotFound, match="incident"):
        svc.create_action(team["riya"], 4242, "x")
    assert count(conn, "action") == 0 and count(conn, "timeline_event") == 0


# AC-T06 / AC-T08
def test_claim_and_claim_owned(svc, conn, team, inc):
    aid = svc.create_action(team["riya"], inc, "x", owner_me=False)
    assert svc.claim_action(team["omar"], aid) is True
    assert svc.get(aid).owner_name == "Omar"
    e = events(conn, inc, "action_owner_changed")
    assert len(e) == 1 and (e[0].payload["old"], e[0].payload["new"], e[0].actor_name) == (None, "Omar", "Omar")
    with pytest.raises(OwnerTaken) as err:
        svc.claim_action(team["riya"], aid)
    assert err.value.owner_name == "Omar" and "Omar" in str(err.value) and "reassign" in str(err.value)
    assert svc.get(aid).owner_name == "Omar" and len(events(conn, inc, "action_owner_changed")) == 1


# AC-T07
def test_two_simultaneous_claims_one_wins(db_path, team, clock):
    c0 = connect(db_path)
    iid = IncidentService(c0, now=clock).declare(team["riya"], "x", "Sev2")
    aid = ActionService(c0, now=clock).create_action(team["riya"], iid, "x", owner_me=False)
    barrier, results = threading.Barrier(2), {}

    def claim(who):
        c = connect(db_path)
        s = ActionService(c, now=clock)
        barrier.wait()
        try:
            s.claim_action(team[who], aid)
            results[who] = "won"
        except OwnerTaken as e:
            results[who] = ("lost", e.owner_name)
        finally:
            c.close()
    ts = [threading.Thread(target=claim, args=(w,)) for w in ("riya", "omar")]
    [t.start() for t in ts]; [t.join() for t in ts]
    winners = [w for w, r in results.items() if r == "won"]
    assert len(winners) == 1
    loser = next(r for r in results.values() if r != "won")
    assert loser[1] == team[winners[0]].name
    assert len(events(c0, iid, "action_owner_changed")) == 1
    c0.close()


# AC-T09
def test_reassign_to_other_to_nobody_and_noop(svc, conn, team, inc):
    aid = svc.create_action(team["riya"], inc, "x")
    assert svc.reassign_action(team["omar"], aid, team["omar"].id) is True      # any responder may reassign
    assert svc.get(aid).owner_name == "Omar"
    p = events(conn, inc, "action_owner_changed")[-1].payload
    assert (p["old"], p["new"]) == ("Riya", "Omar")
    assert svc.reassign_action(team["riya"], aid, None) is True and svc.get(aid).owner_name is None
    n = len(events(conn, inc))
    assert svc.reassign_action(team["riya"], aid, None) is False and len(events(conn, inc)) == n


# AC-T10
def test_reassign_to_invalid_owner(svc, conn, team, inc, pw):
    dee, _ = admin.create_person(conn, "Dee", pw["riya"], is_responder=True)
    admin.deactivate(conn, "Dee")
    aid = svc.create_action(team["riya"], inc, "x")
    n = len(events(conn, inc))
    for bad in (team["sam"].id, dee, 98765):
        with pytest.raises(ValidationError, match="active responder"):
            svc.reassign_action(team["riya"], aid, bad)
    assert svc.get(aid).owner_name == "Riya" and len(events(conn, inc)) == n


# AC-T11
def test_done_reopen_and_repeat(svc, conn, team, inc):
    aid = svc.create_action(team["riya"], inc, "x")
    assert svc.set_status(team["omar"], aid, "done") is True
    assert svc.set_status(team["omar"], aid, "done") is False
    assert svc.set_status(team["riya"], aid, "open") is True
    assert svc.get(aid).status == "open"
    ev = events(conn, inc, "action_status_changed")
    assert [(e.payload["old"], e.payload["new"]) for e in ev] == [("open", "done"), ("done", "open")]
    with pytest.raises(ValidationError):
        svc.set_status(team["riya"], aid, "finished")


# AC-T12
def test_edit_title_due_date_clear_and_no_change(svc, conn, team, inc):
    aid = svc.create_action(team["riya"], inc, "Old title", "2026-12-01")
    assert svc.edit_action(team["omar"], aid, "New title", "2026-12-01") is True
    assert svc.edit_action(team["omar"], aid, "New title", "2026-12-15") is True
    assert svc.edit_action(team["omar"], aid, "New title", "") is True
    assert svc.edit_action(team["omar"], aid, "New title", "") is False
    a = svc.get(aid)
    assert (a.title, a.due_date) == ("New title", None)
    ev = events(conn, inc, "action_details_changed")
    assert len(ev) == 3
    assert ev[0].payload["changes"] == {"title": {"old": "Old title", "new": "New title"}}
    assert ev[1].payload["changes"] == {"due_date": {"old": "2026-12-01", "new": "2026-12-15"}}
    assert ev[2].payload["changes"] == {"due_date": {"old": "2026-12-15", "new": None}}
    with pytest.raises(ValidationError):
        svc.edit_action(team["omar"], aid, "  ", "")


# AC-T13 (completes IC-T10)
def test_closing_the_incident_leaves_actions_alone(svc, conn, team, inc, clock):
    a1 = svc.create_action(team["riya"], inc, "open one", "2026-12-31")
    a2 = svc.create_action(team["omar"], inc, "unowned", owner_me=False)
    before = [action_repo.get(conn, i) for i in (a1, a2)]
    close(conn, team, clock, inc)
    assert IncidentService(conn).get(inc).status == "closed"
    assert [action_repo.get(conn, i) for i in (a1, a2)] == before
    assert all(a.status == "open" for a in before) and [a.owner_name for a in before] == ["Riya", None]


# AC-T14
def test_everything_works_on_a_closed_incident(svc, conn, team, inc, clock):
    a1 = svc.create_action(team["riya"], inc, "x")
    a2 = svc.create_action(team["riya"], inc, "y", owner_me=False)
    close(conn, team, clock, inc)
    assert svc.claim_action(team["omar"], a2) is True
    assert svc.reassign_action(team["omar"], a1, team["omar"].id) is True
    assert svc.set_status(team["omar"], a1, "done") is True
    assert svc.edit_action(team["omar"], a1, "x2", "2027-01-01") is True
    new = svc.create_action(team["omar"], inc, "follow-up found in the review")
    assert svc.get(new).status == "open"
    assert IncidentService(conn).get(inc).status == "closed"


# AC-T15
def test_reopened_incident_keeps_its_actions(svc, conn, team, inc, clock):
    aid = svc.create_action(team["riya"], inc, "x")
    s = IncidentService(conn, now=clock)
    s.change_status(team["riya"], inc, "resolved")
    s.change_status(team["riya"], inc, "investigating")
    a = svc.get(aid)
    assert (a.owner_name, a.status) == ("Riya", "open") and [x.id for x in list_for_incident(conn, inc)] == [aid]


# AC-T16
def test_non_responders_and_signed_out_cannot_change_but_can_read(svc, conn, team, inc):
    aid = svc.create_action(team["riya"], inc, "x", owner_me=False)
    before = (svc.get(aid), count(conn, "timeline_event"))
    for who in (team["sam"], None):
        for op in (lambda: svc.create_action(who, inc, "y"), lambda: svc.claim_action(who, aid),
                   lambda: svc.reassign_action(who, aid, team["omar"].id), lambda: svc.set_status(who, aid, "done"),
                   lambda: svc.edit_action(who, aid, "z", "")):
            with pytest.raises(NotAllowed):
                op()
    assert (svc.get(aid), count(conn, "timeline_event")) == before
    assert get_action(conn, aid).title == "x" and len(open_for_incident(conn, inc)) == 1


def test_deactivated_responder_cannot_change(svc, conn, team, inc, pw):
    admin.deactivate(conn, "Omar")
    gone = people.get_person(conn, team["omar"].id)
    with pytest.raises(NotAllowed):
        svc.create_action(gone, inc, "x")


# AC-T17
def test_timeline_failure_rolls_everything_back(svc, conn, team, inc, monkeypatch):
    open_id = svc.create_action(team["riya"], inc, "open", owner_me=False)
    owned_id = svc.create_action(team["riya"], inc, "owned", "2026-12-01")

    def boom(*a, **k):
        raise tl.RecordError("disk full")
    monkeypatch.setattr(tl, "record", boom)
    snapshot = [action_repo.get(conn, i) for i in (open_id, owned_id)]
    n_actions = count(conn, "action")
    for op in (lambda: svc.create_action(team["riya"], inc, "new"),
               lambda: svc.claim_action(team["omar"], open_id),
               lambda: svc.reassign_action(team["omar"], owned_id, team["omar"].id),
               lambda: svc.set_status(team["omar"], owned_id, "done"),
               lambda: svc.edit_action(team["omar"], owned_id, "changed", "2027-01-01")):
        with pytest.raises(tl.RecordError):
            op()
    assert [action_repo.get(conn, i) for i in (open_id, owned_id)] == snapshot and count(conn, "action") == n_actions


# AC-T21
def test_list_order_open_by_due_date_then_done(svc, team, inc, conn):
    late = svc.create_action(team["riya"], inc, "late", "2026-12-30")
    none1 = svc.create_action(team["riya"], inc, "none 1")
    soon = svc.create_action(team["riya"], inc, "soon", "2026-12-01")
    none2 = svc.create_action(team["riya"], inc, "none 2")
    done = svc.create_action(team["riya"], inc, "done early", "2026-11-01")
    svc.set_status(team["riya"], done, "done")
    assert [a.id for a in svc.list_for_incident(inc)] == [soon, late, none1, none2, done]
    assert [a.id for a in open_for_incident(conn, inc)] == [soon, late, none1, none2]


# AC-T22 (rule level)
@pytest.mark.parametrize("status,due,overdue", [
    ("open", "2026-12-21", True), ("open", "2026-12-22", False), ("open", "2026-12-23", False),
    ("open", None, False), ("done", "2026-01-01", False)])
def test_overdue_rule(status, due, overdue):
    assert domain.is_overdue(status, due, date(2026, 12, 22)) is overdue


def test_repository_update_rejects_unknown_fields(conn):
    with pytest.raises(ValueError, match="cannot update"):
        action_repo.update(conn, 1, incident_id=2)
