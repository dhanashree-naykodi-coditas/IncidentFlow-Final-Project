"""Shared SQLite connection helper (DEC-010). Times are stored in UTC ISO-8601."""
import sqlite3
from datetime import datetime, timezone


def connect(path: str) -> sqlite3.Connection:
    # One connection per request, never shared between requests. FastAPI may run a request's
    # dependency and handler in different worker threads, so same-thread checking is off (CR-01).
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
