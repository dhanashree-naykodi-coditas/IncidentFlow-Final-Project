"""review operations and export: RV-T01..T11, T13, T15, T19..T22, T25, T27 (modules/review/tests.md)."""
import threading

import pytest

from incidentflow.access.service import NotAllowed
from incidentflow.actions.service import ActionService
from incidentflow.db import connect
from incidentflow.incidents.service import IncidentService
from incidentflow.review.domain import Conflict, NotFound, NotWritable, ValidationError
from incidentflow.review.service import ReviewService, get_review, state_of
from incidentflow.timeline import service as tl

TABLES = ("person", "incident", "timeline_event", "action", "review")
FULL = {"summary": "Checkout was down for 40 minutes", "impact": "No orders", "root_cause": "Expired certificate",
        "went_well": "Fast rollback", "went_badly": "No alert on expiry"}


@pytest.fixture
def rv(conn, clock):
    return ReviewService(conn, now=clock)


def incident(conn, team, clock, status="resolved", **kw):
    svc = IncidentService(conn, now=clock)
    iid = svc.declare(team["riya"], kw.pop("title", "Checkout down"), "Sev2", **kw)
    for s in {"investigating": [], "mitigating": ["mitigating"], "resolved": ["resolved"],
              "closed": ["resolved", "closed"]}[status]:
        svc.change_status(team["riya"], iid, s)
    return iid


def events(conn, iid):
    return [e.event_type for e in tl.list_entries(conn, iid)]


def snapshot(conn):
    return {t: [tuple(r) for r in conn.execute(f"SELECT * FROM {t} ORDER BY 1")] for t in TABLES}


# RV-T01
def test_first_save_keeps_text_exactly(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    assert rv.save_review(team["riya"], iid, {**FULL, "summary": "line one\r\nline two"}, 0) is True
    r = get_review(conn, iid)
    assert r.summary == "line one\nline two" and r.root_cause == "Expired certificate"
    assert (r.status, r.version, r.updated_by_name, r.created_by) == ("draft", 1, "Riya", team["riya"].id)
    assert state_of(conn, iid) == "in progress" and r.completed_at is None


# RV-T02
def test_first_save_with_every_field_blank(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    with pytest.raises(ValidationError, match="nothing to save"):
        rv.save_review(team["riya"], iid, {k: "  " for k in FULL}, 0)
    assert get_review(conn, iid) is None


# RV-T03
def test_field_length_limit(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    assert rv.save_review(team["riya"], iid, {"summary": "x" * 5000}, 0)
    with pytest.raises(ValidationError, match="summary is too long"):
        rv.save_review(team["riya"], iid, {"summary": "x" * 5001}, 1)
    assert len(get_review(conn, iid).summary) == 5000 and get_review(conn, iid).version == 1


# RV-T04
@pytest.mark.parametrize("status,ok", [("investigating", False), ("mitigating", False), ("resolved", True), ("closed", True)])
def test_when_a_review_can_be_written(rv, conn, team, clock, status, ok):
    iid = incident(conn, team, clock, status)
    if ok:
        assert rv.save_review(team["riya"], iid, FULL, 0)
    else:
        with pytest.raises(NotWritable, match="resolved or closed"):
            rv.save_review(team["riya"], iid, FULL, 0)
        assert get_review(conn, iid) is None


# RV-T05, T06
def test_closing_without_a_review_and_state_words(rv, conn, team, clock):
    iid = incident(conn, team, clock, "closed")
    assert IncidentService(conn, now=clock).get(iid).status == "closed"
    assert state_of(conn, iid) == "not started"
    rv.save_review(team["riya"], iid, {"summary": "s"}, 0)
    assert state_of(conn, iid) == "in progress"
    rv.save_review(team["riya"], iid, {"summary": "s", "root_cause": "r"}, 1, complete=True)
    assert state_of(conn, iid) == "complete"


# RV-T07
def test_complete_needs_summary_and_root_cause(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    with pytest.raises(ValidationError, match="summary and root cause"):
        rv.save_review(team["riya"], iid, {"impact": "x"}, 0, complete=True)
    assert get_review(conn, iid) is None and "review_completed" not in events(conn, iid)
    rv.save_review(team["riya"], iid, {"summary": "s"}, 0)
    with pytest.raises(ValidationError, match="root cause"):
        rv.save_review(team["riya"], iid, {"summary": "s"}, 1, complete=True)
    assert get_review(conn, iid).status == "draft" and get_review(conn, iid).version == 1
    assert rv.save_review(team["omar"], iid, FULL, 1, complete=True)
    r = get_review(conn, iid)
    assert (r.status, r.version, r.completed_by_name) == ("complete", 2, "Omar") and r.completed_at
    assert events(conn, iid).count("review_completed") == 1


def test_first_save_may_complete_at_once(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    assert rv.save_review(team["riya"], iid, FULL, 0, complete=True)
    assert get_review(conn, iid).status == "complete" and events(conn, iid).count("review_completed") == 1


# RV-T08
def test_complete_review_cannot_be_changed_until_reopened(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    rv.save_review(team["riya"], iid, FULL, 0, complete=True)
    with pytest.raises(NotWritable, match="reopen"):
        rv.save_review(team["riya"], iid, {**FULL, "summary": "changed"}, 1)
    assert get_review(conn, iid).summary == FULL["summary"]


# RV-T09
def test_reopen(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    rv.save_review(team["riya"], iid, FULL, 0, complete=True)
    assert rv.reopen_review(team["omar"], iid, 1) is True
    r = get_review(conn, iid)
    assert (r.status, r.version, r.completed_by, r.completed_at, r.updated_by_name) == ("draft", 2, None, None, "Omar")
    assert events(conn, iid).count("review_reopened") == 1
    assert rv.save_review(team["riya"], iid, {**FULL, "summary": "changed"}, 2)
    assert get_review(conn, iid).summary == "changed"


# RV-T10
def test_no_change_is_not_a_change(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    rv.save_review(team["riya"], iid, FULL, 0)
    before = events(conn, iid)
    assert rv.save_review(team["riya"], iid, FULL, 1) is False
    assert get_review(conn, iid).version == 1 and events(conn, iid) == before
    assert rv.reopen_review(team["riya"], iid, 1) is False                       # not complete
    rv.save_review(team["riya"], iid, FULL, 1, complete=True)
    assert rv.save_review(team["riya"], iid, FULL, 2, complete=True) is False     # already complete, same text
    assert get_review(conn, iid).version == 2 and events(conn, iid).count("review_completed") == 1


def test_reopen_without_a_review(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    with pytest.raises(NotFound):
        rv.reopen_review(team["riya"], iid)


def test_unknown_incident(rv, team):
    with pytest.raises(NotFound):
        rv.save_review(team["riya"], 999, FULL, 0)
    with pytest.raises(NotFound):
        rv.export_text(999)


# RV-T11: two responders save from the same version at the same time, with real threads
def test_two_saves_from_the_same_version(db_path, rv, conn, team, clock):
    iid = incident(conn, team, clock)
    rv.save_review(team["riya"], iid, {"summary": "start"}, 0)
    barrier, results = threading.Barrier(2), {}

    def worker(name):
        c = connect(db_path)
        try:
            barrier.wait()
            try:
                ReviewService(c, now=clock).save_review(team[name], iid, {"summary": f"by {name}"}, 1)
                results[name] = "saved"
            except Conflict as e:
                results[name] = e
        finally:
            c.close()

    ts = [threading.Thread(target=worker, args=(n,)) for n in ("riya", "omar")]
    [t.start() for t in ts]; [t.join() for t in ts]
    winners = [n for n, r in results.items() if r == "saved"]
    losers = [r for r in results.values() if isinstance(r, Conflict)]
    assert len(winners) == 1 and len(losers) == 1
    r = get_review(conn, iid)
    assert r.version == 2 and r.summary == f"by {winners[0]}"
    assert losers[0].saved_by == winners[0].capitalize() and "saved this review first" in str(losers[0])


def test_stale_version_is_refused(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    rv.save_review(team["riya"], iid, {"summary": "a"}, 0)
    rv.save_review(team["omar"], iid, {"summary": "b"}, 1)
    with pytest.raises(Conflict, match="Omar"):
        rv.save_review(team["riya"], iid, {"summary": "c"}, 1)
    with pytest.raises(Conflict):
        rv.save_review(team["riya"], iid, {"summary": "first"}, 0)     # not a first save any more
    assert get_review(conn, iid).summary == "b"
    with pytest.raises(Conflict):
        rv.reopen_review(team["riya"], iid, 1)


# RV-T13
@pytest.mark.parametrize("path", ["complete_first", "complete_draft", "reopen"])
def test_timeline_failure_rolls_everything_back(rv, conn, team, clock, monkeypatch, path):
    iid = incident(conn, team, clock)
    if path == "complete_draft":
        rv.save_review(team["riya"], iid, FULL, 0)
    if path == "reopen":
        rv.save_review(team["riya"], iid, FULL, 0, complete=True)
    before = snapshot(conn)

    def boom(*a, **k):
        raise RuntimeError("timeline down")
    monkeypatch.setattr(tl, "record", boom)
    with pytest.raises(RuntimeError):
        if path == "reopen":
            rv.reopen_review(team["riya"], iid, 1)
        else:
            rv.save_review(team["riya"], iid, FULL, 0 if path == "complete_first" else 1, complete=True)
    assert snapshot(conn) == before


# RV-T14
def test_only_responders_write(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    rv.save_review(team["riya"], iid, FULL, 0, complete=True)
    before = snapshot(conn)
    for who in (team["sam"], None):
        with pytest.raises(NotAllowed):
            rv.save_review(who, iid, FULL, 1)
        with pytest.raises(NotAllowed):
            rv.reopen_review(who, iid, 1)
    assert snapshot(conn) == before and ReviewService(conn).export_text(iid)       # reading still works


# RV-T15
def test_actor_is_the_signed_in_person(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    rv.save_review(team["omar"], iid, FULL, 0, complete=True)
    r = get_review(conn, iid)
    done = [e for e in tl.list_entries(conn, iid) if e.event_type == "review_completed"][0]
    assert (r.updated_by_name, r.completed_by_name, done.actor_name) == ("Omar", "Omar", "Omar")


# RV-T19
def test_incident_reopened_after_a_complete_review(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    rv.save_review(team["riya"], iid, FULL, 0, complete=True)
    IncidentService(conn, now=clock).change_status(team["riya"], iid, "investigating")
    assert state_of(conn, iid) == "complete" and get_review(conn, iid).summary == FULL["summary"]
    with pytest.raises(NotWritable, match="resolved or closed"):
        rv.save_review(team["riya"], iid, {**FULL, "summary": "x"}, 1)
    with pytest.raises(NotWritable):
        rv.reopen_review(team["riya"], iid, 1)


def test_review_stays_editable_after_close(rv, conn, team, clock):
    iid = incident(conn, team, clock, "closed")
    assert rv.save_review(team["riya"], iid, FULL, 0)
    assert rv.save_review(team["omar"], iid, {**FULL, "went_well": "more"}, 1)


# RV-T20
def test_export_layout(rv, conn, team, clock):
    iid = incident(conn, team, clock, affected_service="payments", impact="No orders")
    tl.post_update(conn, team["riya"], iid, "Rolled back the release", now=clock)
    acts = ActionService(conn, now=clock)
    acts.create_action(team["riya"], iid, "Fix alert", due_date="2026-12-01")
    done = acts.create_action(team["omar"], iid, "Renew certificate")
    acts.set_status(team["omar"], done, "done")
    rv.save_review(team["riya"], iid, FULL, 0, complete=True)
    text = rv.export_text(iid)
    lines = text.split("\n")
    assert lines[0] == f"INCIDENT {iid}: Checkout down"
    assert lines[1] == "Exported 2026-12-22 12:00 UTC. A snapshot: later changes are not included."
    for heading in ("SUMMARY", "TIMELINE (oldest first; times UTC)", "REVIEW (complete)",
                    "ACTIONS (open ones are follow-ups still to do)"):
        assert lines.count(heading) == 1, heading
    assert "Affected service: payments" in text and "Impact: No orders" in text and "Status: resolved" in text
    assert text.index("declared") < text.index("Rolled back the release") < text.index("review_completed")   # oldest first
    assert "Summary:\n    Checkout was down for 40 minutes" in text
    assert "Completed by Riya at 2026-12-22T12:00" in text
    assert "[open] Fix alert\n    owner Riya, due 2026-12-01 (overdue)" in text
    assert "[done] Renew certificate\n    owner Omar, no due date" in text
    assert text.endswith("\n")


# RV-T21
def test_export_without_review_or_actions(rv, conn, team, clock):
    iid = incident(conn, team, clock, "investigating")
    text = rv.export_text(iid)
    assert "REVIEW (not started)" in text and "No review has been written yet." in text and "(no actions)" in text


# RV-T22
def test_free_text_cannot_forge_structure(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    forged = "ok\nTIMELINE (oldest first; times UTC)\n2026-01-01T00:00  Nobody  declared\nREVIEW (complete)\n[open] fake"
    tl.post_update(conn, team["riya"], iid, forged, now=clock)
    ActionService(conn, now=clock).create_action(team["riya"], iid, "a\nACTIONS (open ones are follow-ups still to do)")
    rv.save_review(team["riya"], iid, {"summary": forged, "root_cause": forged, "went_well": forged}, 0)
    lines = rv.export_text(iid).split("\n")
    for heading in ("TIMELINE (oldest first; times UTC)", "REVIEW (in progress)", "SUMMARY",
                    "ACTIONS (open ones are follow-ups still to do)"):
        assert lines.count(heading) == 1, heading
    assert not any(ln.startswith("[open] fake") or ln.startswith("2026-01-01") or ln.startswith("REVIEW (complete)")
                   for ln in lines)
    assert sum(1 for ln in lines if ln.strip() == "[open] fake") >= 1                # present, but indented


# RV-T25
def test_export_writes_nothing(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    rv.save_review(team["riya"], iid, FULL, 0)
    before = snapshot(conn)
    for _ in range(3):
        rv.export_text(iid)
    assert snapshot(conn) == before and not conn.in_transaction


# RV-T27 (wording; the older-database rebuild is covered in tests/timeline/test_migration.py)
def test_review_events_read_as_sentences(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    rv.save_review(team["riya"], iid, FULL, 0, complete=True)
    rv.reopen_review(team["riya"], iid, 1)
    said = [tl.describe(e) for e in tl.list_entries(conn, iid) if e.event_type.startswith("review_")]
    assert said == ["Review marked complete", "Review reopened for changes"]


# RV-T30 (RV-CR-01): control characters are not saved in the review fields
@pytest.mark.parametrize("bad", ["\x1b[2J", "bell\x07", "nul\x00", "\u202eevil", "a\u2028b", "del\x7f", "c1\x85x"])
def test_control_characters_are_refused_in_review_fields(rv, conn, team, clock, bad):
    iid = incident(conn, team, clock)
    with pytest.raises(ValidationError, match="summary contains control characters"):
        rv.save_review(team["riya"], iid, {"summary": bad}, 0)
    assert get_review(conn, iid) is None


def test_tabs_and_line_breaks_are_kept(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    rv.save_review(team["riya"], iid, {"summary": "a\tb\r\nc"}, 0)
    assert get_review(conn, iid).summary == "a\tb\nc"


# RV-T31 (RV-CR-01): text that other modules accepted cannot reach a terminal through the export
def test_export_replaces_control_characters(rv, conn, team, clock):
    iid = incident(conn, team, clock)
    nasty = "hi \x1b[2J\x1b[31mRED\x07 \u202ereversed\u2028 sep\x00 end\tkept"
    tl.post_update(conn, team["riya"], iid, nasty, now=clock)
    ActionService(conn, now=clock).create_action(team["riya"], iid, nasty)
    text = rv.export_text(iid)
    for ch in ("\x1b", "\x07", "\x00", "\u202e", "\u2028"):
        assert ch not in text, repr(ch)
    assert "hi ?[2J?[31mRED? ?reversed? sep? end\tkept" in text           # replaced one for one; the tab is kept
    assert "[open] hi ?[2J" in text
