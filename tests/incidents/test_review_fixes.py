"""Code-review fixes for incident-core, timeline and the shared pages (IC-CR-01..07, TL-CR-01..04, XC-13..15)."""
import re
import threading
import time

import pytest

from helpers import csrf_token
from incidentflow import db as dbmod
from incidentflow.access.service import NotAllowed
from incidentflow.db import connect
from incidentflow.incidents import domain
from incidentflow.incidents import repository as incident_repo
from incidentflow.incidents.domain import IncidentClosed
from incidentflow.incidents.service import IncidentService
from incidentflow.timeline import service as tl


@pytest.fixture
def closed(conn, team, clock):
    svc = IncidentService(conn, now=clock)
    iid = svc.declare(team["riya"], "Checkout down", "Sev2", "payments", "no orders")
    svc.change_status(team["riya"], iid, "resolved")
    svc.change_status(team["riya"], iid, "closed")
    return svc, iid


def count(conn):
    return conn.execute("SELECT count(*) FROM timeline_event").fetchone()[0]


# IC-CR-01 / D-027
def test_closed_incident_cannot_be_changed(conn, team, closed):
    svc, iid = closed
    before = (svc.get(iid), count(conn))
    for op in (lambda: svc.change_severity(team["riya"], iid, "Sev1"),
               lambda: svc.edit_details(team["riya"], iid, "x", "y"),
               lambda: svc.claim_lead(team["riya"], iid),
               lambda: svc.reassign_lead(team["riya"], iid, team["omar"].id)):
        with pytest.raises(IncidentClosed):
            op()
    assert (svc.get(iid), count(conn)) == before


def test_closed_incident_web_is_read_only_and_says_why(make_client, conn, closed):
    svc, iid = closed
    c = make_client("riya")
    page = c.get(f"/incidents/{iid}/manage").text
    assert "no longer be changed" in page and "<form" not in page.replace('<form method="post" action="/signout"', "")
    for path, data in ((f"/incidents/{iid}/severity", {"severity": "Sev1"}), (f"/incidents/{iid}/lead/claim", {}),
                       (f"/incidents/{iid}/details", {"impact": "late"})):
        r = c.post(path, data={**data, "csrf_token": csrf_token(c)})
        assert r.status_code == 409 and "closed" in r.text
    assert svc.get(iid).severity == "Sev2"


def test_open_incident_still_changeable_after_reopen(conn, team, clock):
    svc = IncidentService(conn, now=clock)
    iid = svc.declare(team["riya"], "x", "Sev3")
    svc.change_status(team["riya"], iid, "resolved")
    svc.change_status(team["riya"], iid, "investigating")
    assert svc.change_severity(team["riya"], iid, "Sev1") is True


# IC-CR-06: rollback also covers edit_details and reassign_lead
def test_timeline_failure_rolls_back_details_and_lead(conn, team, clock, monkeypatch):
    svc = IncidentService(conn, now=clock)
    iid = svc.declare(team["riya"], "x", "Sev3")

    def boom(*a, **k):
        raise tl.RecordError("disk full")
    monkeypatch.setattr(tl, "record", boom)
    for op in (lambda: svc.edit_details(team["riya"], iid, "svc", "imp"),
               lambda: svc.reassign_lead(team["riya"], iid, team["omar"].id)):
        with pytest.raises(tl.RecordError):
            op()
    i = svc.get(iid)
    assert (i.affected_service, i.impact, i.lead_name) == ("", "", None)


# IC-CR-05
def test_repository_update_rejects_unknown_fields(conn):
    with pytest.raises(ValueError, match="cannot update"):
        incident_repo.update(conn, 1, title="nope")


# TL-CR-01
def test_details_entry_shows_old_and_new_values(conn, team, clock):
    svc = IncidentService(conn, now=clock)
    iid = svc.declare(team["riya"], "x", "Sev3", "search", "")
    svc.edit_details(team["riya"], iid, "search", "orders fail for EU users")
    svc.edit_details(team["riya"], iid, "payments", "orders fail for EU users")
    entries = [e for e in tl.list_entries(conn, iid) if e.event_type == "details_changed"]
    assert tl.describe(entries[0]) == 'Details updated: impact changed from nothing to "orders fail for EU users"'
    assert tl.describe(entries[1]) == 'Details updated: affected service changed from "search" to "payments"'
    svc.edit_details(team["riya"], iid, "payments", "w" * 500)
    long = tl.describe([e for e in tl.list_entries(conn, iid) if e.event_type == "details_changed"][-1])
    assert "..." in long and len(long) < 300


def test_details_values_are_escaped_on_the_timeline_page(make_client, conn, team, clock):
    iid = IncidentService(conn, now=clock).declare(team["riya"], "x", "Sev3")
    c = make_client("riya")
    c.post(f"/incidents/{iid}/details", data={"impact": "<b>bad</b>", "affected_service": "", "csrf_token": csrf_token(c)})
    page = c.get(f"/incidents/{iid}/timeline").text
    assert "&lt;b&gt;bad&lt;/b&gt;" in page and "<b>bad</b>" not in page


# XC-13
def test_ended_session_is_explained_with_sign_in_link_and_text_is_kept(make_client, conn, team, clock):
    iid = IncidentService(conn, now=clock).declare(team["riya"], "x", "Sev3")
    c = make_client("riya")
    token = csrf_token(c)
    c.cookies.clear()                                     # the session is gone
    r = c.post(f"/incidents/{iid}/updates", data={"text": "Rolled back <b>deploy</b>", "csrf_token": token})
    assert r.status_code == 403
    assert "session has ended" in r.text and 'href=\'/signin\'' in r.text
    assert "Your unsaved text" in r.text and "Rolled back &lt;b&gt;deploy&lt;/b&gt;" in r.text
    assert "csrf_token" not in r.text and token not in r.text
    assert len(tl.list_entries(conn, iid)) == 1


def test_signed_out_declare_keeps_typed_fields(make_client):
    c = make_client()
    r = c.post("/incidents", data={"title": "Search is down", "severity": "Sev1", "impact": "all users"})
    assert r.status_code == 403 and "Search is down" in r.text and "all users" in r.text and "session has ended" in r.text


def test_wrong_token_with_valid_session_says_so_and_keeps_text(make_client, conn, team, clock):
    iid = IncidentService(conn, now=clock).declare(team["riya"], "x", "Sev3")
    c = make_client("riya")
    r = c.post(f"/incidents/{iid}/updates", data={"text": "keep me", "csrf_token": "stale"})
    assert r.status_code == 403 and "invalid request token" in r.text and "keep me" in r.text
    assert "session has ended" not in r.text


def test_password_is_never_echoed_by_error_pages(make_client, pw):
    r = make_client().post("/signin", data={"name": "Riya", "password": "wrong-wrong-wrong"})
    assert "wrong-wrong-wrong" not in r.text


# XC-14
def test_security_headers_on_pages_and_static_files(make_client, conn, team, clock):
    iid = IncidentService(conn, now=clock).declare(team["riya"], "x", "Sev3")
    c = make_client("riya")
    for path in ("/incidents", f"/incidents/{iid}", f"/incidents/{iid}/timeline", "/signin", "/static/app.css", "/nope"):
        h = c.get(path).headers
        assert h["x-content-type-options"] == "nosniff" and h["x-frame-options"] == "DENY", path
        assert "script-src 'self'" in h["content-security-policy"] and "frame-ancestors 'none'" in h["content-security-policy"]


def test_no_inline_script_or_style_so_the_csp_holds(make_client, conn, team, clock):
    iid = IncidentService(conn, now=clock).declare(team["riya"], "x", "Sev3")
    c = make_client("riya")
    for path in ("/incidents", "/incidents/new", f"/incidents/{iid}", f"/incidents/{iid}/timeline", "/signin"):
        page = c.get(path).text
        assert "<style" not in page and " style=" not in page and " onclick=" not in page, path
        assert all('src="/static/' in tag for tag in re.findall(r"<script[^>]*>", page)), path
    assert c.get("/static/counter.js").headers["content-type"].startswith("text/javascript")
    assert c.get("/static/app.css").headers["content-type"].startswith("text/css")


# XC-15
def test_busy_database_gives_a_readable_page_and_keeps_text(make_client, db_path, monkeypatch):
    monkeypatch.setattr(dbmod, "BUSY_TIMEOUT_S", 0.3)
    c = make_client("riya")
    token = csrf_token(c)
    hold = connect(db_path)
    hold.execute("BEGIN IMMEDIATE")
    try:
        r = c.post("/incidents", data={"title": "Held up", "severity": "Sev2", "csrf_token": token})
    finally:
        hold.rollback(); hold.close()
    assert r.status_code == 503 and "busy" in r.text and "nothing was saved" in r.text and "Held up" in r.text
    assert "Internal Server Error" not in r.text
    assert IncidentService(connect(db_path)).list_all() == []


def test_bad_ids_give_a_page_not_json(make_client):
    c = make_client()
    r = c.get("/incidents/abc")
    assert r.status_code == 404 and r.headers["content-type"].startswith("text/html")


# IC-CR-02
def test_result_messages_after_changes(make_client, conn, team, clock):
    iid = IncidentService(conn, now=clock).declare(team["riya"], "x", "Sev3")
    c = make_client("riya")
    def change(sev):
        return c.post(f"/incidents/{iid}/severity", data={"severity": sev, "csrf_token": csrf_token(c)}, follow_redirects=True)
    assert "Severity changed." in change("Sev1").text
    assert "No change: the severity was already that." in change("Sev1").text
    assert 'role="status"' not in c.get(f"/incidents/{iid}").text


def test_unknown_or_hostile_message_key_shows_nothing(make_client, conn, team, clock):
    iid = IncidentService(conn, now=clock).declare(team["riya"], "x", "Sev3")
    page = make_client("riya").get(f"/incidents/{iid}?done=<script>alert(1)</script>").text
    assert "<script>alert(1)" not in page and 'role="status"' not in page


def test_declare_and_post_update_show_messages(make_client):
    c = make_client("riya")
    r = c.post("/incidents", data={"title": "x", "severity": "Sev3", "csrf_token": csrf_token(c)}, follow_redirects=True)
    assert "Incident declared." in r.text
    iid = int(str(r.url).rsplit("/", 1)[1].split("?")[0])
    r = c.post(f"/incidents/{iid}/updates", data={"text": "hi", "csrf_token": csrf_token(c)}, follow_redirects=True)
    assert "Update posted." in r.text


# IC-CR-03 / TL-CR-02
def test_labels_and_counter_region(make_client, conn, team, clock):
    iid = IncidentService(conn, now=clock).declare(team["riya"], "x", "Sev3")
    c = make_client("riya")
    assert "Fields last changed" in c.get(f"/incidents/{iid}/manage").text
    assert "Last status update" in c.get("/incidents").text and "Last status update" in c.get(f"/incidents/{iid}").text
    page = c.get(f"/incidents/{iid}/timeline").text
    assert "Last status update" in page
    assert page.count("aria-live") == 1 and 'id="count-sr"' in page and 'id="count" aria-live' not in page


# TL-CR-04
def test_missing_incident_is_its_own_exception(conn, team):
    with pytest.raises(tl.IncidentMissing):
        tl.post_update(conn, team["riya"], 4242, "x")
    assert issubclass(tl.IncidentMissing, tl.UpdateRejected)
