"""incident-view service scenarios (modules/incident-view/tests.md): IV-T02..T06, T09, T12, T16 (data side), T17, T18."""
from datetime import datetime, timedelta, timezone

import pytest

from incidentflow.actions.service import ActionService
from incidentflow.incident_view import domain, service
from incidentflow.incident_view.domain import NotFound
from incidentflow.incidents.service import IncidentService
from incidentflow.timeline import service as tl

NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)


@pytest.fixture
def svc(conn, clock):
    return IncidentService(conn, now=clock)


@pytest.fixture
def acts(conn, clock):
    return ActionService(conn, now=clock)


def at(**delta):
    return (NOW - timedelta(**delta)).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


# IV-T04
@pytest.mark.parametrize("delta,words", [
    (dict(seconds=0), "less than a minute ago"), (dict(seconds=59), "less than a minute ago"),
    (dict(seconds=60), "1 minute ago"), (dict(minutes=2), "2 minutes ago"), (dict(minutes=59), "59 minutes ago"),
    (dict(minutes=60), "1 hour ago"), (dict(hours=23, minutes=59), "23 hours ago"),
    (dict(hours=24), "1 day ago"), (dict(days=3, hours=5), "3 days ago"), (dict(seconds=-30), "just now")])
def test_elapsed_wording(delta, words):
    assert domain.elapsed_words(at(**delta), NOW) == words


def test_elapsed_wording_for_unreadable_time():
    assert domain.elapsed_words(None, NOW) == "time unknown" and domain.elapsed_words("soon", NOW) == "time unknown"


def test_count_words():
    assert domain.count_words(1, "open action") == "1 open action"
    assert domain.count_words(2, "open action") == "2 open actions"
    assert domain.count_words(0, "open action") == "0 open actions"


# IV-T02
def test_last_status_update_with_and_without_updates(conn, svc, clock, team):
    iid = svc.declare(team["riya"], "Down", "Sev2")
    o = service.overview(conn, iid, now=clock)
    assert o.latest_update is None and o.last_update_at == svc.get(iid).declared_at
    assert o.declared_words == "less than a minute ago" and o.as_of == "2026-12-22T12:00:00"
    clock.advance(minutes=3)
    tl.post_update(conn, team["omar"], iid, "Rolled back the release", now=clock)
    clock.advance(minutes=12)
    o = service.overview(conn, iid, now=clock)
    assert (o.latest_update.actor_name, o.latest_update.payload["text"]) == ("Omar", "Rolled back the release")
    assert o.last_update_words == "12 minutes ago" and o.last_update_at == o.latest_update.occurred_at
    clock.advance(minutes=1)
    tl.post_update(conn, team["riya"], iid, "Second update", now=clock)
    assert service.overview(conn, iid, now=clock).latest_update.payload["text"] == "Second update"


# IV-T03
def test_other_changes_do_not_move_last_status_update(conn, svc, acts, clock, team):
    iid = svc.declare(team["riya"], "Down", "Sev2")
    tl.post_update(conn, team["riya"], iid, "first", now=clock)
    before = service.overview(conn, iid, now=clock).last_update_at
    clock.advance(minutes=30)
    svc.change_severity(team["riya"], iid, "Sev1")
    svc.claim_lead(team["omar"], iid)
    acts.create_action(team["riya"], iid, "Restore backup")
    o = service.overview(conn, iid, now=clock)
    assert o.last_update_at == before and o.last_update_words == "30 minutes ago"
    assert o.total_entries == 5            # declared, update, severity, lead, action created


# IV-T05
def test_who_is_doing_what(conn, svc, acts, clock, team):
    iid = svc.declare(team["riya"], "Down", "Sev2")
    svc.claim_lead(team["riya"], iid)
    acts.create_action(team["riya"], iid, "a1", "2026-12-21")                      # Riya, overdue
    acts.create_action(team["riya"], iid, "a2", "2026-12-30")                      # Riya
    acts.create_action(team["omar"], iid, "a3")                                    # Omar
    acts.create_action(team["omar"], iid, "a4", owner_me=False)                    # nobody
    acts.create_action(team["omar"], iid, "a5", owner_me=False)                    # nobody
    done = acts.create_action(team["omar"], iid, "a6", "2026-01-01")
    acts.set_status(team["omar"], done, "done")                                    # done: not counted
    o = service.overview(conn, iid, now=clock)
    assert [(p.name, p.open_count, p.overdue_count) for p in o.people] == [("Riya", 2, 1), ("Omar", 1, 0)]
    assert o.unowned_open == 2 and o.incident.lead_name == "Riya" and o.done_count == 1
    empty = svc.declare(team["riya"], "Quiet", "Sev3")
    q = service.overview(conn, empty, now=clock)
    assert q.people == [] and q.unowned_open == 0 and q.open_actions == []


# IV-T06
def test_open_actions_in_module_order_with_overdue_flag(conn, svc, acts, clock, team):
    iid = svc.declare(team["riya"], "Down", "Sev2")
    late = acts.create_action(team["riya"], iid, "late", "2026-12-30")
    none = acts.create_action(team["riya"], iid, "none")
    past = acts.create_action(team["riya"], iid, "past", "2026-12-01")
    today = acts.create_action(team["riya"], iid, "today", "2026-12-22")
    gone = acts.create_action(team["riya"], iid, "gone", "2026-11-01")
    acts.set_status(team["riya"], gone, "done")
    o = service.overview(conn, iid, now=clock)
    assert [(a.id, flag) for a, flag in o.open_actions] == [(past, True), (today, False), (late, False), (none, False)]
    assert o.done_count == 1


# IV-T09
def test_timeline_slice_is_newest_first_and_limited(conn, svc, clock, team):
    iid = svc.declare(team["riya"], "Down", "Sev2")
    for n in range(24):
        clock.advance(seconds=1)
        tl.post_update(conn, team["riya"], iid, f"u{n}", now=clock)
    o = service.overview(conn, iid, now=clock)
    assert o.total_entries == 25 and len(o.entries) == 20 == service.TIMELINE_SHOWN
    assert [e.payload.get("text") for e in o.entries[:3]] == ["u23", "u22", "u21"]
    assert [e.id for e in o.entries] == sorted((e.id for e in o.entries), reverse=True)
    small = svc.declare(team["riya"], "Small", "Sev3")
    for n in range(4):
        tl.post_update(conn, team["riya"], small, f"s{n}", now=clock)
    s = service.overview(conn, small, now=clock)
    assert s.total_entries == 5 == len(s.entries)


def test_unknown_incident_raises(conn, clock):
    with pytest.raises(NotFound):
        service.overview(conn, 4242, now=clock)


# IV-T12
def test_board_rows_and_order(conn, svc, acts, clock, team):
    a = svc.declare(team["riya"], "A first", "Sev3")
    b = svc.declare(team["riya"], "B second", "Sev2")
    c = svc.declare(team["riya"], "C third", "Sev1")
    for step in ("resolved", "closed"):
        svc.change_status(team["riya"], b, step)               # B closed
    svc.change_status(team["riya"], c, "mitigating")
    acts.create_action(team["riya"], a, "x", "2026-12-01")
    acts.create_action(team["riya"], a, "y")
    acts.create_action(team["riya"], b, "follow-up")
    clock.advance(minutes=7)
    tl.post_update(conn, team["riya"], a, "news", now=clock)
    rows = service.board(conn, now=clock)
    assert [r.incident.id for r in rows] == [c, a, b]          # not closed first, newest first inside each group
    by = {r.incident.id: r for r in rows}
    assert (by[a].open_count, by[a].overdue_count) == (2, 1) and by[b].open_count == 1 and by[c].open_count == 0
    assert by[a].last_update_words == "less than a minute ago" and by[c].last_update_words == "7 minutes ago"


def test_board_empty(conn, clock):
    assert service.board(conn, now=clock) == []


# IV-T18
def test_reads_happen_inside_one_transaction(conn, svc, acts, clock, team, monkeypatch):
    iid = svc.declare(team["riya"], "Down", "Sev2")
    acts.create_action(team["riya"], iid, "x")
    seen = []
    for module, name in ((service.actions, "list_for_incident"), (service.timeline, "list_entries"),
                         (service.timeline, "last_updated"), (service.incidents, "get")):
        original = getattr(module, name)

        def spy(*a, _orig=original, **k):
            seen.append(conn.in_transaction)
            return _orig(*a, **k)
        monkeypatch.setattr(module, name, spy)
    assert not conn.in_transaction
    service.overview(conn, iid, now=clock)
    assert len(seen) >= 4 and all(seen) and not conn.in_transaction      # last_updated also reads the incident
    seen.clear()
    service.board(conn, now=clock)
    assert seen and all(seen) and not conn.in_transaction


def test_joins_a_transaction_that_is_already_open(conn, svc, clock, team):
    iid = svc.declare(team["riya"], "Down", "Sev2")
    conn.execute("BEGIN")
    service.overview(conn, iid, now=clock)
    assert conn.in_transaction                                  # not ended by us
    conn.rollback()
