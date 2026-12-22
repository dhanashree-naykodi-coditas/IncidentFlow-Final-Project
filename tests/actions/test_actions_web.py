"""actions pages: AC-T18..AC-T20, AC-T22..AC-T24 plus access rules (modules/actions/tests.md)."""
import re
from datetime import timedelta

from helpers import csrf_token
from incidentflow.actions.service import ActionService
from incidentflow.db import utcnow
from incidentflow.incidents.service import IncidentService
from incidentflow.timeline import service as tl


def make_incident(conn, team):
    return IncidentService(conn).declare(team["riya"], "Checkout down", "Sev2")


def add(c, iid, title="Restore the backup", owner="me", due="", **extra):
    return c.post(f"/incidents/{iid}/actions", data={"title": title, "owner": owner, "due_date": due,
                                                     "csrf_token": csrf_token(c), **extra}, follow_redirects=False)


def first_action(conn):
    return conn.execute("SELECT id FROM action ORDER BY id").fetchone()[0]


def test_create_flow_pages_and_message(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("riya")
    r = add(c, iid, due="2026-12-31")
    assert r.status_code == 303 and r.headers["location"] == f"/incidents/{iid}/actions?done=action-created"
    page = c.get(r.headers["location"]).text
    assert "Action added." in page and "Restore the backup" in page and "Riya" in page and "2026-12-31" in page
    assert f'href="/incidents/{iid}/actions"' in c.get(f"/incidents/{iid}").text      # link from the incident page


def test_timeline_shows_readable_action_wording(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("riya")
    add(c, iid, due="2026-12-31")
    aid = first_action(conn)
    c.post(f"/actions/{aid}/status", data={"new_status": "done", "csrf_token": csrf_token(c)})
    page = c.get(f"/incidents/{iid}/timeline").text
    assert "Action &#34;Restore the backup&#34; created, owner Riya, due 2026-12-31" in page
    assert "Action &#34;Restore the backup&#34;: status changed from open to done" in page
    assert "{'" not in page


# AC-T18
def test_forms_cannot_name_another_actor(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("riya")
    add(c, iid, created_by=str(team["sam"].id), actor="Sam", author="Sam", owner_id=str(team["omar"].id))
    a = ActionService(conn).get(first_action(conn))
    assert (a.created_by_name, a.owner_name) == ("Riya", "Riya")
    c.post(f"/actions/{a.id}/status", data={"new_status": "done", "actor": "Sam", "csrf_token": csrf_token(c)})
    assert {e.actor_name for e in tl.list_entries(conn, iid)} == {"Riya"}


# AC-T19
def test_writes_need_token_and_ended_session_keeps_typed_title(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("riya")
    assert c.post(f"/incidents/{iid}/actions", data={"title": "x", "owner": "me"}).status_code == 403
    r = c.post(f"/incidents/{iid}/actions", data={"title": "Keep this title", "csrf_token": "stale"})
    assert r.status_code == 403 and "invalid request token" in r.text and "Keep this title" in r.text
    token = csrf_token(c)
    c.cookies.clear()
    r = c.post(f"/incidents/{iid}/actions", data={"title": "Typed <b>title</b>", "csrf_token": token})
    assert r.status_code == 403 and "session has ended" in r.text and "href='/signin'" in r.text
    assert "Typed &lt;b&gt;title&lt;/b&gt;" in r.text and token not in r.text
    assert conn.execute("SELECT count(*) FROM action").fetchone()[0] == 0


# AC-T20
def test_markup_is_shown_as_text_everywhere(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("riya")
    evil = "<script>alert(1)</script><img src=x onerror=alert(2)>"
    add(c, iid, title=evil)
    aid = first_action(conn)
    c.post(f"/actions/{aid}/details", data={"title": evil + "v2", "due_date": "", "csrf_token": csrf_token(c)})
    for path in (f"/incidents/{iid}/actions", f"/actions/{aid}", f"/incidents/{iid}/timeline"):
        page = c.get(path).text
        assert "<script>alert(1)" not in page and "<img src=x" not in page, path
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in c.get(f"/actions/{aid}").text


# AC-T22
def test_overdue_word_only_when_it_applies(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("riya")
    today = utcnow().date()
    add(c, iid, title="past", due=(today - timedelta(days=3)).isoformat())
    add(c, iid, title="today", due=today.isoformat())
    add(c, iid, title="nodate")
    add(c, iid, title="donepast", due=(today - timedelta(days=9)).isoformat())
    ids = {r[1]: r[0] for r in conn.execute("SELECT id, title FROM action")}
    c.post(f"/actions/{ids['donepast']}/status", data={"new_status": "done", "csrf_token": csrf_token(c)})
    rows = {m[0]: m[1] for m in re.findall(r"<tr><td><a href=\"/actions/\d+\">(\w+)</a></td>(.*?)</tr>",
                                         c.get(f"/incidents/{iid}/actions").text, re.S)}
    assert "(Overdue)" in rows["past"]
    assert all("(Overdue)" not in rows[k] for k in ("today", "nodate", "donepast"))
    assert "(Overdue)" in c.get(f"/actions/{ids['past']}").text


# AC-T23
def test_claim_conflict_names_the_owner(make_client, conn, team):
    iid = make_incident(conn, team)
    a, b = make_client("riya"), make_client("omar")
    add(a, iid, owner="nobody")
    aid = first_action(conn)
    assert a.post(f"/actions/{aid}/claim", data={"csrf_token": csrf_token(a)}, follow_redirects=False).status_code == 303
    r = b.post(f"/actions/{aid}/claim", data={"csrf_token": csrf_token(b)})
    assert r.status_code == 409 and "Riya" in r.text and "reassign" in r.text
    assert ActionService(conn).get(aid).owner_name == "Riya"


# AC-T24
def test_headers_messages_and_no_inline_code(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("riya")
    add(c, iid, due="2026-12-31")
    aid = first_action(conn)
    for path in (f"/incidents/{iid}/actions", f"/actions/{aid}"):
        r = c.get(path)
        assert r.headers["x-frame-options"] == "DENY" and "script-src 'self'" in r.headers["content-security-policy"]
        assert "<style" not in r.text and " style=" not in r.text and "<script" not in r.text
    def go(path, data):
        return c.post(path, data={**data, "csrf_token": csrf_token(c)}, follow_redirects=True).text
    assert "Status changed." in go(f"/actions/{aid}/status", {"new_status": "done"})
    assert "No change: the status was already that." in go(f"/actions/{aid}/status", {"new_status": "done"})
    assert "Owner changed." in go(f"/actions/{aid}/owner", {"owner_id": str(team["omar"].id)})
    assert "No change: that was already the owner." in go(f"/actions/{aid}/owner", {"owner_id": str(team["omar"].id)})
    assert "Changes saved." in go(f"/actions/{aid}/details", {"title": "Renamed", "due_date": ""})
    assert "No change to the action." in go(f"/actions/{aid}/details", {"title": "Renamed", "due_date": ""})
    assert 'role="status"' not in c.get(f"/actions/{aid}").text


def test_readers_see_everything_but_cannot_change(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("riya")
    add(c, iid, owner="nobody")
    aid = first_action(conn)
    for reader in (make_client(), make_client("sam")):
        for path in (f"/incidents/{iid}/actions", f"/actions/{aid}"):
            r = reader.get(path)
            assert r.status_code == 200 and "<button" not in r.text and "Sign in as a responder" in r.text
        for path, data in ((f"/actions/{aid}/claim", {}), (f"/actions/{aid}/status", {"new_status": "done"}),
                           (f"/actions/{aid}/owner", {"owner_id": ""}), (f"/actions/{aid}/details", {"title": "z"}),
                           (f"/incidents/{iid}/actions", {"title": "z"})):
            assert reader.post(path, data=data).status_code == 403
    assert ActionService(conn).get(aid).owner_name is None


def test_closed_incident_page_explains_and_still_allows_actions(make_client, conn, team):
    iid = make_incident(conn, team)
    s = IncidentService(conn)
    s.change_status(team["riya"], iid, "resolved"); s.change_status(team["riya"], iid, "closed")
    c = make_client("riya")
    page = c.get(f"/incidents/{iid}/actions").text
    assert "Incident is closed. Actions stay open as follow-ups." in page and "Add an action" in page
    assert add(c, iid, title="follow-up from review").status_code == 303


def test_accessible_button_names_include_the_action(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("riya")
    add(c, iid, title="Restore backup", owner="nobody")
    page = c.get(f"/incidents/{iid}/actions").text
    assert 'aria-label="Claim: Restore backup"' in page and 'aria-label="Mark done: Restore backup"' in page
    assert 'for="title"' in page and 'for="owner"' in page and 'type="date"' in page and "Do not paste secrets" in page


def test_validation_errors_keep_typed_text_and_status_400(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("riya")
    r = add(c, iid, title="Keep me", due="31/12/2026")
    assert r.status_code == 400 and "due date" in r.text and 'value="Keep me"' in r.text
    r = add(c, iid, title="  ")
    assert r.status_code == 400 and "title is required" in r.text
    assert conn.execute("SELECT count(*) FROM action").fetchone()[0] == 0
    add(c, iid, title="ok")
    aid = first_action(conn)
    r = c.post(f"/actions/{aid}/details", data={"title": "", "due_date": "", "csrf_token": csrf_token(c)})
    assert r.status_code == 400 and "title is required" in r.text


def test_unknown_things_give_readable_pages(make_client):
    c = make_client("riya")
    assert c.get("/incidents/99/actions").status_code == 404 and c.get("/actions/99").status_code == 404
    assert c.get("/actions/abc").status_code == 404
    assert c.post("/incidents/99/actions", data={"title": "x", "csrf_token": csrf_token(c)}).status_code == 404
    assert c.post("/actions/99/status", data={"new_status": "done", "csrf_token": csrf_token(c)}).status_code == 404
    assert c.post("/actions/99/owner", data={"owner_id": "x", "csrf_token": csrf_token(c)}).status_code == 400
