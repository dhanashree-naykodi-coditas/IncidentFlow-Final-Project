"""The only code that touches the access tables (design.md)."""
import sqlite3
from dataclasses import dataclass

SCHEMA = """
CREATE TABLE IF NOT EXISTS person (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE COLLATE NOCASE CHECK (length(trim(name)) > 0),
  is_responder INTEGER NOT NULL DEFAULT 0 CHECK (is_responder IN (0, 1)),
  active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1)),
  password_hash TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS session (
  id TEXT PRIMARY KEY,
  person_id INTEGER NOT NULL REFERENCES person(id),
  created_at TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  token TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS login_failure (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL COLLATE NOCASE,
  at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_login_failure ON login_failure(name, at);
"""


@dataclass(frozen=True)
class Person:
    id: int
    name: str
    is_responder: bool
    active: bool


def _person(row) -> Person:
    return Person(row["id"], row["name"], bool(row["is_responder"]), bool(row["active"]))


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()


def add_person(conn, name, password_hash, is_responder, created_at) -> int:
    try:
        cur = conn.execute(
            "INSERT INTO person (name, password_hash, is_responder, created_at) VALUES (?,?,?,?)",
            (name.strip(), password_hash, int(is_responder), created_at),
        )
        conn.commit()
    except sqlite3.Error:
        conn.rollback()   # a failed insert must not leave a transaction (and a lock) open
        raise
    return cur.lastrowid


def get_person_row(conn, name):
    return conn.execute("SELECT * FROM person WHERE name = ?", (name.strip(),)).fetchone()


def get_person(conn, person_id) -> Person | None:
    row = conn.execute("SELECT * FROM person WHERE id = ?", (person_id,)).fetchone()
    return _person(row) if row else None


def list_active(conn) -> list[Person]:
    rows = conn.execute("SELECT * FROM person WHERE active = 1 ORDER BY name").fetchall()
    return [_person(r) for r in rows]


def update_person(conn, name, **fields) -> bool:
    allowed = {"is_responder", "active", "password_hash"}
    assert set(fields) <= allowed
    sets = ", ".join(f"{k} = ?" for k in fields)
    cur = conn.execute(f"UPDATE person SET {sets} WHERE name = ?", (*fields.values(), name.strip()))
    conn.commit()
    return cur.rowcount == 1


def create_session(conn, sid, person_id, created_at, expires_at, token) -> None:
    conn.execute(
        "INSERT INTO session (id, person_id, created_at, expires_at, token) VALUES (?,?,?,?,?)",
        (sid, person_id, created_at, expires_at, token),
    )
    conn.commit()


def get_session(conn, sid):
    return conn.execute("SELECT * FROM session WHERE id = ?", (sid,)).fetchone()


def delete_session(conn, sid) -> None:
    conn.execute("DELETE FROM session WHERE id = ?", (sid,))
    conn.commit()


def record_failure(conn, name, at) -> None:
    conn.execute("INSERT INTO login_failure (name, at) VALUES (?,?)", (name.strip(), at))
    conn.commit()


def failures_since(conn, name, since) -> list[str]:
    rows = conn.execute(
        "SELECT at FROM login_failure WHERE name = ? AND at >= ? ORDER BY at", (name.strip(), since)
    ).fetchall()
    return [r["at"] for r in rows]


def prune_failures(conn, before) -> None:
    conn.execute("DELETE FROM login_failure WHERE at < ?", (before,))
    conn.commit()


def clear_failures(conn, name) -> None:
    conn.execute("DELETE FROM login_failure WHERE name = ?", (name.strip(),))
    conn.commit()
