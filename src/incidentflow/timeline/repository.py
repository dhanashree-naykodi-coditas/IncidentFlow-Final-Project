"""The only code that touches the timeline_event table. Append-only (timeline-R03)."""
import json
from dataclasses import dataclass

EVENT_TYPES = (
    "declared", "severity_changed", "details_changed", "status_changed", "reopened", "lead_changed",
    "update", "action_created", "action_owner_changed", "action_status_changed", "action_details_changed",
    "review_completed", "review_reopened",
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS timeline_event (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  incident_id INTEGER NOT NULL REFERENCES incident(id),
  event_type TEXT NOT NULL CHECK (event_type IN ({types})),
  actor_person_id INTEGER NOT NULL REFERENCES person(id),
  occurred_at TEXT NOT NULL,
  payload TEXT NOT NULL DEFAULT '{{}}'
);
CREATE INDEX IF NOT EXISTS ix_timeline_incident ON timeline_event(incident_id, occurred_at, id);
CREATE TRIGGER IF NOT EXISTS timeline_no_update BEFORE UPDATE ON timeline_event
  BEGIN SELECT RAISE(ABORT, 'timeline entries cannot be changed'); END;
CREATE TRIGGER IF NOT EXISTS timeline_no_delete BEFORE DELETE ON timeline_event
  BEGIN SELECT RAISE(ABORT, 'timeline entries cannot be deleted'); END;
""".format(types=", ".join(f"'{t}'" for t in EVENT_TYPES))


@dataclass(frozen=True)
class Entry:
    id: int
    incident_id: int
    event_type: str
    actor_id: int
    actor_name: str
    occurred_at: str
    payload: dict


def init_schema(conn) -> None:
    """Create the table, or bring an older database up to the current event-type list first."""
    row = conn.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'timeline_event'").fetchone()
    if row and any(f"'{t}'" not in row["sql"] for t in EVENT_TYPES):
        _rebuild(conn)
    conn.executescript(SCHEMA)
    conn.commit()


def _rebuild(conn) -> None:
    """The one sanctioned rewrite of the table (D-029, TL-N02): SQLite cannot change a stored list of
    allowed event types in place, so the table is recreated and every entry copied across unchanged
    (same ids, times, actors, payloads). Runs in one transaction; on failure nothing changes."""
    try:
        conn.executescript(
            "BEGIN;"
            "DROP TRIGGER IF EXISTS timeline_no_update;"
            "DROP TRIGGER IF EXISTS timeline_no_delete;"
            "DROP INDEX IF EXISTS ix_timeline_incident;"
            "ALTER TABLE timeline_event RENAME TO timeline_event_old;"
            + SCHEMA +
            "INSERT INTO timeline_event (id, incident_id, event_type, actor_person_id, occurred_at, payload) "
            "SELECT id, incident_id, event_type, actor_person_id, occurred_at, payload FROM timeline_event_old "
            "ORDER BY id;"
            "DROP TABLE timeline_event_old;"
            "COMMIT;")
    except BaseException:
        conn.rollback()
        raise


def insert(conn, incident_id, event_type, actor_id, occurred_at, payload) -> int:
    cur = conn.execute(
        "INSERT INTO timeline_event (incident_id, event_type, actor_person_id, occurred_at, payload) "
        "VALUES (?,?,?,?,?)",
        (incident_id, event_type, actor_id, occurred_at, json.dumps(payload, ensure_ascii=False)),
    )
    return cur.lastrowid


def list_for(conn, incident_id) -> list[Entry]:
    rows = conn.execute(
        "SELECT t.*, p.name AS actor_name FROM timeline_event t JOIN person p ON p.id = t.actor_person_id "
        "WHERE t.incident_id = ? ORDER BY t.occurred_at, t.id", (incident_id,)).fetchall()
    return [Entry(r["id"], r["incident_id"], r["event_type"], r["actor_person_id"], r["actor_name"],
                  r["occurred_at"], json.loads(r["payload"])) for r in rows]


def latest_update_time(conn, incident_id) -> str | None:
    r = conn.execute("SELECT max(occurred_at) AS t FROM timeline_event WHERE incident_id = ? "
                     "AND event_type = 'update'", (incident_id,)).fetchone()
    return r["t"]


def person_exists(conn, person_id) -> bool:
    return conn.execute("SELECT 1 FROM person WHERE id = ?", (person_id,)).fetchone() is not None
