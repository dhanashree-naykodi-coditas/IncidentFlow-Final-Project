"""The only code that touches the incident table. Never commits: the service owns the transaction."""
from dataclasses import dataclass

SCHEMA = """
CREATE TABLE IF NOT EXISTS incident (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL CHECK (length(trim(title)) > 0),
  severity TEXT NOT NULL CHECK (severity IN ('Sev1','Sev2','Sev3')),
  status TEXT NOT NULL CHECK (status IN ('investigating','mitigating','resolved','closed')),
  affected_service TEXT NOT NULL DEFAULT '',
  impact TEXT NOT NULL DEFAULT '',
  lead_person_id INTEGER REFERENCES person(id),
  declared_by INTEGER NOT NULL REFERENCES person(id),
  declared_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
"""

_SELECT = """
SELECT i.*, l.name AS lead_name, d.name AS declared_by_name
FROM incident i
LEFT JOIN person l ON l.id = i.lead_person_id
JOIN person d ON d.id = i.declared_by
"""


@dataclass(frozen=True)
class Incident:
    id: int
    title: str
    severity: str
    status: str
    affected_service: str
    impact: str
    lead_person_id: int | None
    lead_name: str | None
    declared_by: int
    declared_by_name: str
    declared_at: str
    updated_at: str


def _inc(r) -> Incident:
    return Incident(r["id"], r["title"], r["severity"], r["status"], r["affected_service"], r["impact"],
                    r["lead_person_id"], r["lead_name"], r["declared_by"], r["declared_by_name"],
                    r["declared_at"], r["updated_at"])


def init_schema(conn) -> None:
    conn.executescript(SCHEMA)
    conn.commit()


def insert(conn, title, severity, affected_service, impact, declared_by, at) -> int:
    cur = conn.execute(
        "INSERT INTO incident (title, severity, status, affected_service, impact, declared_by, "
        "declared_at, updated_at) VALUES (?,?,?,?,?,?,?,?)",
        (title, severity, "investigating", affected_service, impact, declared_by, at, at),
    )
    return cur.lastrowid


def get(conn, incident_id) -> Incident | None:
    r = conn.execute(_SELECT + " WHERE i.id = ?", (incident_id,)).fetchone()
    return _inc(r) if r else None


def list_all(conn) -> list[Incident]:
    return [_inc(r) for r in conn.execute(_SELECT + " ORDER BY i.id DESC").fetchall()]


def exists(conn, incident_id) -> bool:
    return conn.execute("SELECT 1 FROM incident WHERE id = ?", (incident_id,)).fetchone() is not None


def get_status(conn, incident_id) -> str | None:
    r = conn.execute("SELECT status FROM incident WHERE id = ?", (incident_id,)).fetchone()
    return r["status"] if r else None


def update(conn, incident_id, **fields) -> None:
    allowed = {"severity", "status", "affected_service", "impact", "lead_person_id", "updated_at"}
    if not set(fields) <= allowed:
        raise ValueError(f"cannot update fields: {sorted(set(fields) - allowed)}")
    sets = ", ".join(f"{k} = ?" for k in fields)
    conn.execute(f"UPDATE incident SET {sets} WHERE id = ?", (*fields.values(), incident_id))


def claim_lead_if_free(conn, incident_id, person_id, at) -> bool:
    """First claim wins (EC-001): a single conditional update, checked by row count."""
    cur = conn.execute(
        "UPDATE incident SET lead_person_id = ?, updated_at = ? WHERE id = ? AND lead_person_id IS NULL",
        (person_id, at, incident_id),
    )
    return cur.rowcount == 1
