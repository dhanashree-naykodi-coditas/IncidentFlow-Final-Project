import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))


# ---- shared fixtures for incident-core / timeline tests (access tests define their own) ----
import re
import secrets
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

LOCAL_PEER = ("127.0.0.1", 50000)


class FixedClock:
    """Injectable clock; stays still unless advanced, so same-instant entries can be tested."""

    def __init__(self):
        self.t = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)

    def __call__(self):
        return self.t

    def advance(self, **kw):
        self.t += timedelta(**kw)


@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "t.db")


@pytest.fixture
def app(db_path):
    from incidentflow.main import create_app
    return create_app(db_path)


@pytest.fixture
def conn(db_path, app):
    from incidentflow.db import connect
    c = connect(db_path)
    yield c
    c.close()


@pytest.fixture
def clock():
    return FixedClock()


@pytest.fixture
def pw():
    """Test passwords are generated at test time and never written to files."""
    return {n: secrets.token_urlsafe(14) for n in ("riya", "omar", "sam")}


@pytest.fixture
def team(conn, pw):
    """riya and omar are responders; sam can only read."""
    from incidentflow.access import admin, repository as people
    out = {}
    for name, resp in (("riya", True), ("omar", True), ("sam", False)):
        pid, _ = admin.create_person(conn, name.capitalize(), pw[name], is_responder=resp)
        out[name] = people.get_person(conn, pid)
    return out


@pytest.fixture
def make_client(app, team, pw):
    """make_client('riya') gives a signed-in client; make_client() an anonymous one."""
    def make(name=None):
        c = TestClient(app, base_url="http://localhost", client=LOCAL_PEER)
        if name:
            r = c.post("/signin", data={"name": name.capitalize(), "password": pw[name]}, follow_redirects=False)
            assert r.status_code == 303
        return c
    return make
