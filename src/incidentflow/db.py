"""Shared SQLite connection helper (DEC-010). Times are stored in UTC ISO-8601."""
import sqlite3
from datetime import datetime, timezone


BUSY_TIMEOUT_S = 10   # how long a write waits for another writer before giving up (XC-15)


def connect(path: str) -> sqlite3.Connection:
    # One connection per request, never shared between requests. FastAPI may run a request's
    # dependency and handler in different worker threads, so same-thread checking is off (CR-01).
    conn = sqlite3.connect(path, timeout=BUSY_TIMEOUT_S, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


from contextlib import contextmanager  # noqa: E402


@contextmanager
def transaction(conn):
    """One transaction per user action (DEC-010, DEC-011).

    BEGIN IMMEDIATE takes the write lock first, so concurrent changes are applied one after
    another and each reads the true current values. Nested use joins the caller's transaction.
    """
    if conn.in_transaction:
        yield
        return
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        conn.rollback()
        raise
    else:
        conn.commit()


@contextmanager
def read_snapshot(conn):
    """All reads inside see one consistent state (IV-F08, RV export). A transaction already open is joined,
    not ended; otherwise it is begun here and ended without changes."""
    if conn.in_transaction:
        yield
        return
    conn.execute("BEGIN")
    try:
        yield
    finally:
        conn.rollback()
