"""AC-K1: the new event type, bringing an older database up to date, and readable action wording (TL-CR-05)."""
import json
import sqlite3

import pytest

from incidentflow.access import repository as people
from incidentflow.incidents import repository as incident_repo
from incidentflow.timeline import repository as repo
from incidentflow.timeline import service as tl

NEW_TYPE = "action_details_changed"


def old_database(path):
    """A database as MOD-03 created it before D-029: the stored type list lacks the new type."""
    c = sqlite3.connect(path)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    people.init_schema(c); incident_repo.init_schema(c)
    c.executescript(repo.SCHEMA.replace(", 'action_details_changed', 'review_completed', 'review_reopened'", ""))
    c.execute("INSERT INTO person (name, password_hash, is_responder, created_at) VALUES ('Riya', 'x', 1, 't')")
    c.execute("INSERT INTO incident (title, severity, status, declared_by, declared_at, updated_at) "
              "VALUES ('Down', 'Sev2', 'investigating', 1, 't', 't')")
    for i, (t, p) in enumerate((("declared", {"title": "Down", "severity": "Sev2"}), ("update", {"text": "hello"}),
                                ("action_created", {"title": "x"}))):
        c.execute("INSERT INTO timeline_event (id, incident_id, event_type, actor_person_id, occurred_at, payload) "
                  "VALUES (?,?,?,?,?,?)", (10 + i * 5, 1, t, 1, f"2026-12-22T10:0{i}:00.000000Z", json.dumps(p)))
    c.commit()
    return c


def rows(c):
    return [tuple(r) for r in c.execute("SELECT * FROM timeline_event ORDER BY id")]


def test_new_type_is_in_the_allowed_list():
    assert NEW_TYPE in repo.EVENT_TYPES and f"'{NEW_TYPE}'" in repo.SCHEMA


def test_old_database_is_rebuilt_keeping_every_entry(tmp_path):
    c = old_database(str(tmp_path / "old.db"))
    with pytest.raises(sqlite3.IntegrityError):                       # the old list really lacks the type
        c.execute("INSERT INTO timeline_event (incident_id, event_type, actor_person_id, occurred_at) "
                  f"VALUES (1, '{NEW_TYPE}', 1, 't')")
    c.rollback()
    before = rows(c)
    repo.init_schema(c)
    assert rows(c) == before                                          # same ids, times, actors, payloads
    repo.init_schema(c)                                               # running again changes nothing
    assert rows(c) == before
    new_id = repo.insert(c, 1, NEW_TYPE, 1, "2026-12-22T11:00:00.000000Z", {"title": "x"})
    c.commit()
    assert new_id == 21                                               # numbering continues after the highest id
    assert [e.id for e in repo.list_for(c, 1)] == [10, 15, 20, 21]


def test_rebuilt_table_is_still_append_only_and_indexed(tmp_path):
    c = old_database(str(tmp_path / "old.db"))
    repo.init_schema(c)
    with pytest.raises(sqlite3.IntegrityError, match="cannot be changed"):
        c.execute("UPDATE timeline_event SET payload = '{}'")
    with pytest.raises(sqlite3.IntegrityError, match="cannot be deleted"):
        c.execute("DELETE FROM timeline_event")
    names = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE tbl_name = 'timeline_event'")}
    assert {"ix_timeline_incident", "timeline_no_update", "timeline_no_delete"} <= names
    assert "timeline_event_old" not in {r[0] for r in c.execute("SELECT name FROM sqlite_master")}


def test_failed_rebuild_changes_nothing(tmp_path, monkeypatch):
    c = old_database(str(tmp_path / "old.db"))
    before = rows(c)
    monkeypatch.setattr(repo, "SCHEMA", repo.SCHEMA + "THIS IS NOT SQL;")
    with pytest.raises(sqlite3.Error):
        repo.init_schema(c)
    monkeypatch.undo()
    assert rows(c) == before
    assert "timeline_event" in {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def entry(t, payload):
    return repo.Entry(1, 1, t, 1, "Riya", "t", payload)


def test_action_events_read_as_sentences():
    d = tl.describe
    assert d(entry("action_created", {"title": "Restore", "owner": "Riya", "due_date": "2026-12-31"})) == \
        'Action "Restore" created, owner Riya, due 2026-12-31'
    assert d(entry("action_created", {"title": "Restore", "owner": None})) == 'Action "Restore" created, owner nobody'
    assert d(entry("action_owner_changed", {"title": "R", "old": None, "new": "Omar"})) == \
        'Action "R": owner changed from nobody to Omar'
    assert d(entry("action_status_changed", {"title": "R", "old": "open", "new": "done"})) == \
        'Action "R": status changed from open to done'
    assert d(entry("action_details_changed", {"title": "N", "changes": {
        "title": {"old": "O", "new": "N"}, "due_date": {"old": None, "new": "2026-12-31"}}})) == \
        'Action "N" edited: title changed from "O" to "N"; due date changed from nothing to "2026-12-31"'


def test_action_events_with_missing_details_still_read_sensibly():
    assert tl.describe(entry("action_created", {"title": "rollback"})) == 'Action "rollback" created, owner nobody'
    assert tl.describe(entry("action_status_changed", {})).startswith("Action: status changed")
    assert "{" not in tl.describe(entry("action_owner_changed", {}))
