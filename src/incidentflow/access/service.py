"""Access operations from modules/access/spec.md."""
import hmac
import secrets
import sqlite3
from datetime import timedelta
from typing import Callable

from ..db import iso, utcnow
from . import repository as repo
from .passwords import DUMMY_HASH, verify_password
from .repository import Person

SESSION_HOURS = 12      # D-023
MAX_FAILURES = 5        # D-023
FAILURE_WINDOW_MIN = 10
LOCK_MIN = 5

MAX_NAME_LENGTH = 100   # longer names cannot belong to anyone and are never stored (CR-03)

GENERIC_FAILURE = "name or password is wrong"


class SignInError(Exception):
    """Wrong name/password. The message never says which (access-R08)."""


class Throttled(SignInError):
    """Too many failures for this name (applies to unknown names too, so nothing leaks)."""


class NotAllowed(Exception):
    """Not signed in, inactive, or not a responder (access-R02)."""


class AccessService:
    def __init__(self, conn: sqlite3.Connection, now: Callable = utcnow):
        self.conn = conn
        self.now = now

    # -- sign in / out ------------------------------------------------------
    def sign_in(self, name: str, password: str, old_session_id: str | None = None) -> str:
        name = (name or "").strip()
        now = self.now()
        self._check_throttle(name, now)
        too_long = len(name) > MAX_NAME_LENGTH
        row = repo.get_person_row(self.conn, name) if name and not too_long else None
        if row is not None:
            ok = verify_password(password or "", row["password_hash"])
        else:
            verify_password(password or "", DUMMY_HASH)  # equalise timing
            ok = False
        if not ok or not row["active"]:
            if not too_long:                       # oversize names are not stored (CR-03)
                repo.record_failure(self.conn, name, iso(now))
            raise SignInError(GENERIC_FAILURE)
        if old_session_id:                       # no session fixation (AX-S04)
            repo.delete_session(self.conn, old_session_id)
        repo.clear_failures(self.conn, name)
        sid = secrets.token_urlsafe(32)
        repo.create_session(
            self.conn, sid, row["id"], iso(now),
            iso(now + timedelta(hours=SESSION_HOURS)), secrets.token_urlsafe(32),
        )
        return sid

    def sign_out(self, session_id: str | None) -> None:
        if session_id:
            repo.delete_session(self.conn, session_id)

    def _check_throttle(self, name: str, now) -> None:
        since = iso(now - timedelta(minutes=FAILURE_WINDOW_MIN))
        repo.prune_failures(self.conn, since)      # rows older than the window are useless (CR-03)
        fails = repo.failures_since(self.conn, name, since)
        if len(fails) >= MAX_FAILURES:
            last = max(fails)
            if iso(now - timedelta(minutes=LOCK_MIN)) < last:
                raise Throttled("too many attempts; try again in a few minutes")

    # -- who is the current person -----------------------------------------
    def current_person(self, session_id: str | None) -> Person | None:
        if not session_id:
            return None
        sess = repo.get_session(self.conn, session_id)
        if sess is None:
            return None
        person = repo.get_person(self.conn, sess["person_id"])
        if sess["expires_at"] <= iso(self.now()) or person is None or not person.active:
            repo.delete_session(self.conn, session_id)   # ends the session
            return None
        return person

    def require_responder(self, session_id: str | None) -> Person:
        person = self.current_person(session_id)
        if person is None:
            raise NotAllowed("sign in to make changes")
        if not person.is_responder:
            raise NotAllowed("only responders can make changes")
        return person

    def list_people(self) -> list[Person]:
        return repo.list_active(self.conn)

    # -- request-forgery token (access-R06) ---------------------------------
    def issue_token(self, session_id: str | None) -> str | None:
        if self.current_person(session_id) is None:
            return None
        return repo.get_session(self.conn, session_id)["token"]

    def check_token(self, session_id: str | None, token: str | None) -> bool:
        expected = self.issue_token(session_id)
        return bool(expected and token) and hmac.compare_digest(expected, token)
