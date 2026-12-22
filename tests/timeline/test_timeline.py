"""timeline service scenarios TL-T01..TL-T12 (modules/timeline/tests.md)."""
import sqlite3

import pytest

from incidentflow.access.service import NotAllowed
from incidentflow.db import transaction
from incidentflow.incidents.service import IncidentService
from incidentflow.timeline import service as tl
from incidentflow.timeline.service import RecordError, UpdateRejected


@pytest.fixture
def inc(conn, team, clock):
    return IncidentService(conn, now=clock).declare(team["riya"], "Checkout down", "Sev2")


def count(conn):
    return conn.execute("SELECT count(*) FROM timeline_event").fetchone()[0]


# TL-T01
def test_responder_posts_update(conn, team, inc, clock):
    clock.advance(minutes=5)
    eid = tl.post_update(conn, team["omar"], inc, "  Rolled back deploy  ", now=clock)
    last = tl.list_entries(conn, inc)[-1]
    assert (last.id, last.event_type, last.actor_name, last.payload) == (eid, "update", "Omar", {"text": "Rolled back deploy"})
    assert last.occurred_at == "2026-12-22T12:05:00.000000Z"


# TL-T02
@pytest.mark.parametrize("text", ["", "   ", "x" * 2001, None])
def test_bad_update_text_rejected(conn, team, inc, text):
    before = count(conn)
    with pytest.raises(UpdateRejected):
        tl.post_update(conn, team["riya"], inc, text)
    assert count(conn) == before


def test_update_of_exactly_2000_characters_is_allowed(conn, team, inc):
    tl.post_update(conn, team["riya"], inc, "x" * 2000)


# TL-T03
def test_record_valid_event_returns_id(conn, team, inc):
    eid = tl.record(conn, inc, "severity_changed", team["riya"].id, {"old": "Sev2", "new": "Sev1"})
    conn.commit()
    assert tl.list_entries(conn, inc)[-1].id == eid


# TL-T04
@pytest.mark.parametrize("args", [(1, "nonsense", True), (999, "update", True), (1, "update", False)])
def test_record_rejects_bad_calls(conn, team, inc, args):
    incident_id, etype, with_actor = args
    before = count(conn)
    with pytest.raises(RecordError):
        tl.record(conn, incident_id, etype, team["riya"].id if with_actor else None, {})
    assert count(conn) == before
    with pytest.raises(RecordError):
        tl.record(conn, inc, "update", 987654, {})       # unknown actor


# TL-T05
def test_rollback_of_callers_transaction_removes_entry(conn, team, inc):
    before = count(conn)
    with pytest.raises(RuntimeError):
        with transaction(conn):
            tl.record(conn, inc, "update", team["riya"].id, {"text": "x"})
            raise RuntimeError("caller fails after record")
    assert count(conn) == before


# TL-T06
def test_entries_cannot_be_edited_or_deleted(conn, team, inc):
    with pytest.raises(sqlite3.IntegrityError, match="cannot be changed"):
        conn.execute("UPDATE timeline_event SET payload = '{}'")
    with pytest.raises(sqlite3.IntegrityError, match="cannot be deleted"):
        conn.execute("DELETE FROM timeline_event")
    assert not hasattr(tl, "edit_entry") and not hasattr(tl, "delete_entry")


# TL-T07
def test_simultaneous_updates_are_all_kept_in_order(conn, team, inc, clock):
    a = tl.post_update(conn, team["riya"], inc, "first", now=clock)
    b = tl.post_update(conn, team["omar"], inc, "second", now=clock)     # same instant
    ups = [e for e in tl.list_entries(conn, inc) if e.event_type == "update"]
    assert [e.id for e in ups] == [a, b] and ups[0].occurred_at == ups[1].occurred_at


# TL-T08
def test_last_updated(conn, team, inc, clock):
    declared_at = tl.list_entries(conn, inc)[0].occurred_at
    assert tl.last_updated(conn, inc) == declared_at          # no updates yet
    clock.advance(hours=1)
    IncidentService(conn, now=clock).change_severity(team["riya"], inc, "Sev1")
    assert tl.last_updated(conn, inc) == declared_at          # other events do not count (D-021)
    clock.advance(hours=1)
    tl.post_update(conn, team["riya"], inc, "mitigating", now=clock)
    assert tl.last_updated(conn, inc) == "2026-12-22T14:00:00.000000Z"


# TL-T09
def test_non_responder_cannot_post_but_can_list(conn, team, inc):
    before = count(conn)
    for who in (team["sam"], None):
        with pytest.raises(NotAllowed):
            tl.post_update(conn, who, inc, "hello")
    assert count(conn) == before and len(tl.list_entries(conn, inc)) == 1


# TL-T10
def test_no_updates_on_closed_incident(conn, team, inc, clock):
    s = IncidentService(conn, now=clock)
    s.change_status(team["riya"], inc, "resolved"); s.change_status(team["riya"], inc, "closed")
    before = count(conn)
    with pytest.raises(UpdateRejected, match="closed"):
        tl.post_update(conn, team["riya"], inc, "late note")
    assert count(conn) == before
    with pytest.raises(UpdateRejected, match="not found"):
        tl.post_update(conn, team["riya"], 4242, "x")


# TL-T11
def test_duplicate_note_is_an_ordinary_update(conn, team, inc):
    tl.post_update(conn, team["riya"], inc, "Possible duplicate of incident 7")
    last = tl.list_entries(conn, inc)[-1]
    assert last.event_type == "update" and "duplicate" in tl.describe(last)


# TL-T12
def test_timeline_shows_events_from_every_module_in_time_order(conn, team, inc, clock):
    s = IncidentService(conn, now=clock)
    clock.advance(minutes=1); s.change_severity(team["riya"], inc, "Sev1")
    clock.advance(minutes=1); tl.record(conn, inc, "action_created", team["omar"].id, {"title": "rollback"}, now=clock)
    clock.advance(minutes=1); tl.post_update(conn, team["omar"], inc, "done", now=clock)
    clock.advance(minutes=1); s.change_status(team["riya"], inc, "resolved")
    conn.commit()
    ents = tl.list_entries(conn, inc)
    assert [e.event_type for e in ents] == ["declared", "severity_changed", "action_created", "update", "status_changed"]
    assert [e.occurred_at for e in ents] == sorted(e.occurred_at for e in ents)
    assert all(tl.describe(e) for e in ents)
