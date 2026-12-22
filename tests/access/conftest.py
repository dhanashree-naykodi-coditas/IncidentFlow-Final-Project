import secrets
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from incidentflow.access import AccessService, init_schema
from incidentflow.access import admin
from incidentflow.db import connect
from incidentflow.main import create_app


LOCAL = ("127.0.0.1", 50000)  # connecting address used by tests unless stated


class Clock:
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
def conn(db_path):
    c = connect(db_path)
    init_schema(c)
    yield c
    c.close()


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def svc(conn, clock):
    return AccessService(conn, now=clock)


@pytest.fixture
def pw():
    """Test passwords are generated at test time, never written to files (tests.md)."""
    return {"resp": secrets.token_urlsafe(14), "reader": secrets.token_urlsafe(14)}


@pytest.fixture
def people(conn, pw):
    admin.create_person(conn, "Riya", pw["resp"], is_responder=True)
    admin.create_person(conn, "Sam", pw["reader"], is_responder=False)


@pytest.fixture
def client(db_path, people):
    return TestClient(create_app(db_path), base_url="http://localhost", client=LOCAL)
