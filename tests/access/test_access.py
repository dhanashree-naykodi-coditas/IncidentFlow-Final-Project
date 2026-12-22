"""Scenarios AX-T01..AX-T15 from modules/access/tests.md."""
import re
from pathlib import Path

import pytest
from fastapi import Depends, Form
from fastapi.testclient import TestClient

from incidentflow import access
from incidentflow.access import NotAllowed, SignInError, Throttled, admin
from incidentflow.access import repository as repo
from incidentflow.access.passwords import hash_password, verify_password
from incidentflow.access.service import GENERIC_FAILURE
from incidentflow.db import connect
from incidentflow.main import create_app

LOCAL = ("127.0.0.1", 50000)


def signin(client, name, password):
    return client.post("/signin", data={"name": name, "password": password}, follow_redirects=False)


# AX-T01
def test_valid_sign_in_identifies_person(svc, people, pw):
    sid = svc.sign_in("Riya", pw["resp"])
    p = svc.current_person(sid)
    assert p.name == "Riya" and p.is_responder


# AX-T02
def test_wrong_password_and_unknown_name_give_same_message(svc, people, pw):
    with pytest.raises(SignInError) as a:
        svc.sign_in("Riya", "wrong-password-1")
    with pytest.raises(SignInError) as b:
        svc.sign_in("Nobody", "wrong-password-1")
    assert str(a.value) == str(b.value) == GENERIC_FAILURE


# AX-T03
def test_sign_in_replaces_old_session(svc, people, pw):
    old = svc.sign_in("Riya", pw["resp"])
    new = svc.sign_in("Riya", pw["resp"], old_session_id=old)
    assert new != old
    assert svc.current_person(old) is None and svc.current_person(new) is not None


# AX-T04
def test_non_responder_cannot_change(svc, people, pw):
    sid = svc.sign_in("Sam", pw["reader"])
    with pytest.raises(NotAllowed):
        svc.require_responder(sid)
    with pytest.raises(NotAllowed):
        svc.require_responder(None)
    assert svc.require_responder(svc.sign_in("Riya", pw["resp"])).name == "Riya"


# AX-T05
def test_deactivated_person_session_ends(svc, conn, people, pw):
    sid = svc.sign_in("Riya", pw["resp"])
    admin.deactivate(conn, "Riya")
    with pytest.raises(NotAllowed):
        svc.require_responder(sid)
    assert repo.get_session(conn, sid) is None
    with pytest.raises(SignInError):
        svc.sign_in("Riya", pw["resp"])


def make_toy_app(db_path):
    """The real app plus a toy read route and write routes, like other modules will add."""
    app = create_app(db_path)

    @app.get("/read")
    def read():
        return {"ok": "anyone can read"}

    @app.post("/write")
    def write(person=Depends(access.responder_dep), csrf=Depends(access.csrf_dep),
              actor: str = Form("")):
        return {"actor": person.name}

    @app.post("/write-no-csrf")
    def write2(person=Depends(access.responder_dep)):
        return {"actor": person.name}

    return app


def session_token(db_path, sid):
    conn = connect(db_path)
    try:
        return repo.get_session(conn, sid)["token"]
    finally:
        conn.close()


def toy_client(db_path, base="http://localhost", peer=LOCAL):
    return TestClient(make_toy_app(db_path), base_url=base, client=peer)


def signed_in_client(db_path, name, password, base="http://localhost"):
    c = toy_client(db_path, base)
    assert signin(c, name, password).status_code == 303
    return c, session_token(db_path, c.cookies.get("session"))
    return c, token


# AX-T06
def test_actor_comes_from_session_not_form(db_path, people, pw):
    c, token = signed_in_client(db_path, "Riya", pw["resp"])
    r = c.post("/write", data={"actor": "Sam", "csrf_token": token})
    assert r.status_code == 200 and r.json() == {"actor": "Riya"}


# AX-T07
def test_only_salted_hashes_stored(db_path, conn, people, pw):
    rows = conn.execute("SELECT password_hash FROM person").fetchall()
    assert all(r[0].startswith("scrypt$") for r in rows)
    assert pw["resp"] not in "".join(r[0] for r in rows)
    conn.close()
    assert pw["resp"].encode() not in Path(db_path).read_bytes()
    assert hash_password(pw["resp"]) != hash_password(pw["resp"])  # salted
    assert verify_password(pw["resp"], hash_password(pw["resp"]))


# AX-T08
def test_state_change_needs_valid_token(db_path, people, pw):
    c, token = signed_in_client(db_path, "Riya", pw["resp"])
    assert c.post("/write", data={}).status_code == 403
    assert c.post("/write", data={"csrf_token": "wrong"}).status_code == 403
    assert c.post("/write", data={"csrf_token": token}).status_code == 200
    anon = toy_client(db_path)
    assert anon.post("/write", data={"csrf_token": token}).status_code == 403


# AX-T09
def test_session_expires_after_12_hours(svc, clock, people, pw):
    sid = svc.sign_in("Riya", pw["resp"])
    clock.advance(hours=11, minutes=59)
    assert svc.current_person(sid) is not None
    clock.advance(minutes=2)
    assert svc.current_person(sid) is None


# AX-T10
def test_throttle_after_five_failures(svc, clock, people, pw):
    for _ in range(5):
        with pytest.raises(SignInError):
            svc.sign_in("Riya", "wrong-password-1")
    with pytest.raises(Throttled):          # even the right password waits
        svc.sign_in("Riya", pw["resp"])
    for _ in range(5):                      # unknown names are throttled the same way
        with pytest.raises(SignInError):
            svc.sign_in("Ghost", "wrong-password-1")
    with pytest.raises(Throttled):
        svc.sign_in("Ghost", "wrong-password-1")
    clock.advance(minutes=5, seconds=1)
    assert svc.sign_in("Riya", pw["resp"])


# AX-T11
def test_short_password_rejected(conn):
    with pytest.raises(ValueError):
        admin.create_person(conn, "Short", "123456789")
    pid, generated = admin.create_person(conn, "Gen")
    assert generated and len(generated) >= 10


# AX-T12
def test_list_people_active_only(svc, conn, people):
    admin.deactivate(conn, "Sam")
    assert [p.name for p in svc.list_people()] == ["Riya"]


# AX-T13
def test_sign_in_page_labels_and_roles(client):
    html = client.get("/signin").text
    for field in ("name", "password"):
        assert f'<label for="{field}">' in html and f'id="{field}"' in html
    assert '<html lang="en">' in html and "<main>" in html


# AX-T14
def test_reads_open_writes_need_sign_in(db_path, people, pw):
    anon = toy_client(db_path)
    assert anon.get("/read").status_code == 200
    assert anon.get("/signin").status_code == 200
    assert anon.post("/write-no-csrf").status_code == 403
    sam, _ = signed_in_client(db_path, "Sam", pw["reader"])
    assert sam.get("/read").status_code == 200
    assert sam.post("/write-no-csrf").status_code == 403


# AX-T15
def test_https_required_off_localhost(db_path, people, pw):
    app = create_app(db_path)
    plain = TestClient(app, base_url="http://intranet.example", client=("10.0.0.5", 1234))
    assert signin(plain, "Riya", pw["resp"]).status_code == 403
    tls = TestClient(app, base_url="https://intranet.example", client=("10.0.0.5", 1234))
    r = signin(tls, "Riya", pw["resp"])
    assert r.status_code == 303 and "secure" in r.headers["set-cookie"].lower()
    local = TestClient(app, base_url="http://127.0.0.1", client=LOCAL)
    assert signin(local, "Riya", pw["resp"]).status_code == 303


# CR-04: a forged Host header from a non-local address does not bypass the HTTPS rule
def test_forged_localhost_host_from_remote_peer_is_refused(db_path, people, pw):
    forged = TestClient(create_app(db_path), base_url="http://localhost", client=("10.0.0.5", 1234))
    assert signin(forged, "Riya", pw["resp"]).status_code == 403


# Extra: cookie flags (AX-S04), output escaping (XC-05), sign-out
def test_cookie_flags_and_sign_out(db_path, people, pw):
    c, token = signed_in_client(db_path, "Riya", pw["resp"])
    ck = c.get("/signin").text
    assert "Signed in as Riya" in ck
    r = c.post("/signin", data={"name": "Riya", "password": pw["resp"]}, follow_redirects=False)
    flags = r.headers["set-cookie"].lower()
    assert "httponly" in flags and "samesite=lax" in flags
    assert c.post("/signout", data={"csrf_token": "x"}).status_code == 403
    tok = repo.get_session(__import__("incidentflow.db", fromlist=["connect"]).connect(db_path),
                           c.cookies.get("session"))["token"]
    assert c.post("/signout", data={"csrf_token": tok}).status_code in (200, 303)
    assert c.post("/write-no-csrf").status_code == 403


def test_error_page_escapes_markup(client):
    r = signin(client, "<script>alert(1)</script>", "x" * 12)
    assert r.status_code == 401 and "<script>" not in r.text


# CR-08
def test_token_pages_are_not_cached(client):
    assert client.get("/signin").headers["cache-control"] == "no-store"
    assert signin(client, "Riya", "wrong-password-1").headers["cache-control"] == "no-store"


# CR-06
def test_names_are_unique_ignoring_case(conn, people):
    with pytest.raises(ValueError, match="already exists"):
        admin.create_person(conn, "riya", None)


def test_sign_in_name_is_case_insensitive(svc, people, pw):
    assert svc.current_person(svc.sign_in("RIYA", pw["resp"])).name == "Riya"


# CR-07
def test_admin_cli_duplicate_name_is_a_clear_error(db_path, people, capsys):
    assert admin.main(["--db", db_path, "create", "Riya"]) == 1
    err = capsys.readouterr().err
    assert "already exists" in err and "Traceback" not in err
    assert admin.main(["--db", db_path, "deactivate", "Nobody"]) == 1
