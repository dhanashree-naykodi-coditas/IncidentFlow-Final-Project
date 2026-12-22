"""The only code that touches the action table. Never commits: the service owns the transaction."""
from dataclasses import dataclass

SCHEMA = """
CREATE TABLE IF NOT EXISTS action (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  incident_id INTEGER NOT NULL REFERENCES incident(id),
  title TEXT NOT NULL CHECK (length(trim(title)) > 0),
  status TEXT NOT NULL CHECK (status IN ('open','done')),
  owner_person_id INTEGER REFERENCES person(id),
  due_date TEXT,
  created_by INTEGER NOT NULL REFERENCES person(id),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_action_incident ON action(incident_id, status);
"""

_SELECT = """
SELECT a.*, o.name AS owner_name, c.name AS created_by_name
FROM action a
LEFT JOIN person o ON o.id = a.owner_person_id
JOIN person c ON c.id = a.created_by
"""
# open first, earliest due date first, no due date last, then by id; done actions after
_ORDER = " ORDER BY (a.status = 'done'), (a.due_date IS NULL), a.due_date, a.id"


@dataclass(frozen=True)
class Action:
    id: int
    incident_id: int
    title: str
    status: str
    owner_person_id: int | None
    owner_name: str | None
    due_date: str | None
    created_by: int
    created_by_name: str
    created_at: str
    updated_at: str


def _action(r) -> Action:
    return Action(r["id"], r["incident_id"], r["title"], r["status"], r["owner_person_id"], r["owner_name"],
                  r["due_date"], r["created_by"], r["created_by_name"], r["created_at"], r["updated_at"])


def init_schema(conn) -> None:
    conn.executescript(SCHEMA)
    conn.commit()


def insert(conn, incident_id, title, owner_id, due_date, created_by, at) -> int:
    cur = conn.execute(
        "INSERT INTO action (incident_id, title, status, owner_person_id, due_date, created_by, created_at, "
        "updated_at) VALUES (?,?,?,?,?,?,?,?)",
        (incident_id, title, "open", owner_id, due_date, created_by, at, at))
    return cur.lastrowid


def get(conn, action_id) -> Action | None:
    r = conn.execute(_SELECT + " WHERE a.id = ?", (action_id,)).fetchone()
    return _action(r) if r else None


def list_for_incident(conn, incident_id) -> list[Action]:
    return [_action(r) for r in conn.execute(_SELECT + " WHERE a.incident_id = ?" + _ORDER, (incident_id,))]


def open_for_incident(conn, incident_id) -> list[Action]:
    return [_action(r) for r in conn.execute(
        _SELECT + " WHERE a.incident_id = ? AND a.status = 'open'" + _ORDER, (incident_id,))]


def update(conn, action_id, **fields) -> None:
    allowed = {"title", "status", "owner_person_id", "due_date", "updated_at"}
    if not set(fields) <= allowed:
        raise ValueError(f"cannot update fields: {sorted(set(fields) - allowed)}")
    sets = ", ".join(f"{k} = ?" for k in fields)
    conn.execute(f"UPDATE action SET {sets} WHERE id = ?", (*fields.values(), action_id))


def claim_if_free(conn, action_id, person_id, at) -> bool:
    """First claim wins (EC-001): one conditional update, checked by row count."""
    cur = conn.execute("UPDATE action SET owner_person_id = ?, updated_at = ? WHERE id = ? AND owner_person_id IS NULL",
                       (person_id, at, action_id))
    return cur.rowcount == 1
