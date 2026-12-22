"""The only code that touches the review table. Never commits: the service owns the transaction."""
from dataclasses import dataclass

SCHEMA = """
CREATE TABLE IF NOT EXISTS review (
  incident_id INTEGER PRIMARY KEY REFERENCES incident(id),
  summary TEXT NOT NULL DEFAULT '',
  impact TEXT NOT NULL DEFAULT '',
  root_cause TEXT NOT NULL DEFAULT '',
  went_well TEXT NOT NULL DEFAULT '',
  went_badly TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL CHECK (status IN ('draft','complete')),
  version INTEGER NOT NULL CHECK (version >= 1),
  created_by INTEGER NOT NULL REFERENCES person(id),
  created_at TEXT NOT NULL,
  updated_by INTEGER NOT NULL REFERENCES person(id),
  updated_at TEXT NOT NULL,
  completed_by INTEGER REFERENCES person(id),
  completed_at TEXT
);
"""

_SELECT = """
SELECT r.*, u.name AS updated_by_name, c.name AS completed_by_name
FROM review r
JOIN person u ON u.id = r.updated_by
LEFT JOIN person c ON c.id = r.completed_by
"""


@dataclass(frozen=True)
class Review:
    incident_id: int
    summary: str
    impact: str
    root_cause: str
    went_well: str
    went_badly: str
    status: str
    version: int
    created_by: int
    created_at: str
    updated_by: int
    updated_by_name: str
    updated_at: str
    completed_by: int | None
    completed_by_name: str | None
    completed_at: str | None

    def fields(self) -> dict:
        return {k: getattr(self, k) for k in ("summary", "impact", "root_cause", "went_well", "went_badly")}


def _review(r) -> Review:
    return Review(r["incident_id"], r["summary"], r["impact"], r["root_cause"], r["went_well"], r["went_badly"],
                  r["status"], r["version"], r["created_by"], r["created_at"], r["updated_by"],
                  r["updated_by_name"], r["updated_at"], r["completed_by"], r["completed_by_name"],
                  r["completed_at"])


def init_schema(conn) -> None:
    conn.executescript(SCHEMA)


def get(conn, incident_id) -> Review | None:
    r = conn.execute(_SELECT + " WHERE r.incident_id = ?", (incident_id,)).fetchone()
    return _review(r) if r else None


def insert(conn, incident_id, fields: dict, status, actor_id, at) -> None:
    done = (actor_id, at) if status == "complete" else (None, None)
    conn.execute(
        "INSERT INTO review (incident_id, summary, impact, root_cause, went_well, went_badly, status, version, "
        "created_by, created_at, updated_by, updated_at, completed_by, completed_at) "
        "VALUES (?,?,?,?,?,?,?,1,?,?,?,?,?,?)",
        (incident_id, fields["summary"], fields["impact"], fields["root_cause"], fields["went_well"],
         fields["went_badly"], status, actor_id, at, actor_id, at, *done))


def update_if_version(conn, incident_id, version, fields: dict, status, actor_id, at) -> bool:
    """One conditional update decides the save, checked by row count (RV-F05)."""
    done = (actor_id, at) if status == "complete" else (None, None)
    cur = conn.execute(
        "UPDATE review SET summary=?, impact=?, root_cause=?, went_well=?, went_badly=?, status=?, "
        "version = version + 1, updated_by=?, updated_at=?, completed_by=?, completed_at=? "
        "WHERE incident_id = ? AND version = ?",
        (fields["summary"], fields["impact"], fields["root_cause"], fields["went_well"], fields["went_badly"],
         status, actor_id, at, *done, incident_id, version))
    return cur.rowcount == 1


def reopen_if_version(conn, incident_id, version, actor_id, at) -> bool:
    cur = conn.execute(
        "UPDATE review SET status='draft', version = version + 1, updated_by=?, updated_at=?, "
        "completed_by=NULL, completed_at=NULL WHERE incident_id = ? AND version = ? AND status = 'complete'",
        (actor_id, at, incident_id, version))
    return cur.rowcount == 1
