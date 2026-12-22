"""incident-view pages: IV-T01, T07, T08, T10, T11, T13..T17, T19, T20, T22, T23 (modules/incident-view/tests.md)."""
import re
import time
from datetime import timedelta

from helpers import csrf_token
from incidentflow.access import admin
from incidentflow.actions.service import ActionService
from incidentflow.db import transaction, utcnow
from incidentflow.incidents.service import IncidentService
from incidentflow.timeline import service as tl

TABLES = ("person", "incident", "timeline_event", "action")


def make(conn, team, **kw):
    return IncidentService(conn).declare(team["riya"], kw.pop("title", "Checkout down"), kw.pop("severity", "Sev2"), **kw)


def snapshot(conn):
    return {t: [tuple(r) for r in conn.execute(f"SELECT * FROM {t} ORDER BY 1")] for t in TABLES}


# IV-T01
def test_signed_out_reader_sees_the_whole_picture(make_client, conn, team):
    iid = make(conn, team, affected_service="payments", impact="No orders")
    IncidentService(conn).claim_lead(team["omar"], iid)
    page = make_client().get(f"/incidents/{iid}")
    assert page.status_code == 200
    for text in ("Incident %d: Checkout down" % iid, "investigating", "Sev2", "Omar", "payments", "No orders",
                 "Declared by", "Riya", "Last status update", "Who is doing what", "Timeline", "Shown as of"):
        assert text in page.text, text
    assert "<form" not in page.text and "<button" not in page.text
    assert "Sign in as a responder to change anything." in page.text


# IV-T02 (page side) and T17
def test_last_update_text_and_as_of_line(make_client, conn, team):
    iid = make(conn, team)
    c = make_client("omar")
    assert "No status update yet." in c.get(f"/incidents/{iid}").text
    tl.post_update(conn, team["omar"], iid, "Rolled back the release")
    page = c.get(f"/incidents/{iid}").text
    assert "<blockquote>Rolled back the release</blockquote>" in page and "by Omar" in page and "less than a minute ago" in page
    stamp = re.search(r"Shown as of (\S+) UTC\. Reload the page to see changes\.", page).group(1)
    assert abs((utcnow().replace(tzinfo=None) - __import__("datetime").datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%S")).total_seconds()) < 30


# IV-T07
def test_closed_incident_shows_follow_ups(make_client, conn, team):
    iid = make(conn, team)
    ActionService(conn).create_action(team["riya"], iid, "Write the post-mortem")
    s = IncidentService(conn)
    s.change_status(team["riya"], iid, "resolved"); s.change_status(team["riya"], iid, "closed")
    page = make_client().get(f"/incidents/{iid}").text
    assert "Follow-ups still open" in page and "Write the post-mortem" in page and "Open actions</h2>" not in page


# IV-T08
def test_reopened_incident_shows_whole_history(make_client, conn, team):
    iid = make(conn, team)
    s = IncidentService(conn)
    s.change_status(team["riya"], iid, "resolved"); s.change_status(team["riya"], iid, "investigating")
    page = make_client().get(f"/incidents/{iid}").text
    assert "status changed from investigating to resolved" in page.lower() or "resolved" in page
    assert page.count("<td>status_changed</td>") + page.count("<td>reopened</td>") == 2


# IV-T09 (page side)
def test_timeline_limit_message_and_link(make_client, conn, team):
    iid = make(conn, team)
    for n in range(24):
        tl.post_update(conn, team["riya"], iid, f"note {n}")
    page = make_client().get(f"/incidents/{iid}").text
    assert "Showing the latest 20 of 25." in page and page.count("<td>update</td>") == 20
    assert page.index("note 23") < page.index("note 5") and "note 3<" not in page
    assert f'href="/incidents/{iid}/timeline">Full timeline' in page
    small = make(conn, team, title="Small")
    assert "Showing the latest" not in make_client().get(f"/incidents/{small}").text


# IV-T10
def test_every_event_type_reads_as_a_sentence(make_client, conn, team):
    iid = make(conn, team)
    s, a = IncidentService(conn), ActionService(conn)
    s.change_severity(team["riya"], iid, "Sev1"); s.edit_details(team["riya"], iid, "api", "slow"); s.claim_lead(team["riya"], iid)
    s.change_status(team["riya"], iid, "resolved"); s.change_status(team["riya"], iid, "investigating")
    tl.post_update(conn, team["riya"], iid, "hello")
    aid = a.create_action(team["riya"], iid, "Fix it", "2026-12-31")
    a.claim_action(team["omar"], aid) if False else a.reassign_action(team["riya"], aid, team["omar"].id)
    a.set_status(team["omar"], aid, "done"); a.edit_action(team["omar"], aid, "Fix it properly", "")
    page = make_client().get(f"/incidents/{iid}").text
    assert "{'" not in page and '{&#39;' not in page and "None" not in page
    assert "Fix it properly" in page and "owner changed from Riya to Omar" in page


# IV-T11
def test_markup_is_shown_as_text(make_client, conn, team, pw):
    evil = "<script>alert(1)</script>"
    pid, _ = admin.create_person(conn, "<b>Zed</b>", pw["riya"], is_responder=True)
    from incidentflow.access import repository as people
    zed = people.get_person(conn, pid)
    iid = IncidentService(conn).declare(zed, evil + "title", "Sev2", affected_service=evil + "svc", impact=evil + "imp")
    IncidentService(conn).claim_lead(zed, iid)
    tl.post_update(conn, zed, iid, evil + "update")
    ActionService(conn).create_action(zed, iid, evil + "action")
    c = make_client()
    for path in (f"/incidents/{iid}", "/incidents"):
        page = c.get(path).text
        assert "<script>alert(1)" not in page and "<b>Zed</b>" not in page, path
    assert "&lt;script&gt;alert(1)&lt;/script&gt;title" in c.get(f"/incidents/{iid}").text
    assert "&lt;b&gt;Zed&lt;/b&gt;" in c.get(f"/incidents/{iid}").text


# IV-T12 (page side) and T13
def test_list_page_columns_and_empty_state(make_client, conn, team):
    assert "No incidents yet." in make_client().get("/incidents").text
    a = make(conn, team, title="First")
    ActionService(conn).create_action(team["riya"], a, "late", (utcnow().date() - timedelta(days=2)).isoformat())
    ActionService(conn).create_action(team["riya"], a, "fine")
    page = make_client("sam").get("/incidents").text
    assert "Anyone can read incidents. Sign in as a responder to declare or change them." in page
    assert "Declare an incident" not in page and "Last status update" in page
    assert re.search(r"<td>2 \(1 overdue\)</td>", page)
    assert "Declare an incident" in make_client("riya").get("/incidents").text
    assert make_client().get("/", follow_redirects=False).headers["location"] == "/incidents"


# IV-T14
def test_links_by_role_and_no_forms(make_client, conn, team):
    iid = make(conn, team)
    mine = ("Change this incident", "Post an update", "Add or change actions")
    for who, expect_links in (("riya", True), ("sam", False), (None, False)):
        page = make_client(who).get(f"/incidents/{iid}").text
        assert ("Full timeline" in page) and ("All actions" in page)
        assert all((t in page) is expect_links for t in mine), who
        assert ("Sign in as a responder to change anything." in page) is (not expect_links)
        assert "<form" not in page.replace('<form method="post" action="/signout"', "") and "<textarea" not in page


# IV-T15
def test_unknown_and_bad_ids(make_client):
    c = make_client()
    r = c.get("/incidents/4242")
    assert r.status_code == 404 and "incident not found" in r.text and "text/html" in r.headers["content-type"]
    assert c.get("/incidents/abc").status_code in (404, 422) and "text/html" in c.get("/incidents/abc").headers["content-type"]
    huge = "99999999999999999999"                       # larger than the database can store (IV-S04)
    for path in (f"/incidents/{huge}", f"/incidents/{huge}/manage", f"/incidents/{huge}/timeline",
                 f"/incidents/{huge}/actions", f"/actions/{huge}"):
        r = c.get(path)
        assert r.status_code == 404 and "text/html" in r.headers["content-type"] and "Internal Server Error" not in r.text, path


# IV-T16
def test_a_get_writes_nothing(make_client, conn, team):
    iid = make(conn, team)
    ActionService(conn).create_action(team["riya"], iid, "x")
    tl.post_update(conn, team["riya"], iid, "u")
    conn.commit()
    before = snapshot(conn)
    for who in (None, "sam", "riya"):
        c = make_client(who)
        for path in (f"/incidents/{iid}", "/incidents", "/", "/incidents/4242"):
            c.get(path)
    assert snapshot(conn) == before


# IV-T19
def test_headers_and_no_inline_code(make_client, conn, team):
    iid = make(conn, team)
    for path in (f"/incidents/{iid}", "/incidents"):
        r = make_client("riya").get(path)
        assert r.headers["x-frame-options"] == "DENY" and "script-src 'self'" in r.headers["content-security-policy"]
        assert "<script" not in r.text and "<style" not in r.text and " style=" not in r.text


# IV-T20
def test_structure_for_assistive_technology(make_client, conn, team):
    iid = make(conn, team)
    ActionService(conn).create_action(team["riya"], iid, "Late one", "2026-01-01")
    page = make_client().get(f"/incidents/{iid}").text
    assert page.count("<h1>") == 1
    heads = re.findall(r"<h2>(.*?)</h2>", page)
    assert heads == ["Summary", "Last status update", "Who is doing what", "Open actions", "Timeline", "More"]
    assert page.count("<table>") == page.count("<caption>") == 3
    assert all(m for m in re.findall(r"<th scope=\"(?:row|col)\">", page)) and "<th>" not in page
    assert "(Overdue)" in page and "investigating" in page and "Sev2" in page


# IV-T22
def test_list_at_evaluation_scale(make_client, conn, team):
    s, a = IncidentService(conn), ActionService(conn)
    with transaction(conn):
        for n in range(200):
            iid = s.declare(team["riya"], f"Incident {n}", "Sev3")
            for m in range(10):
                a.create_action(team["riya"], iid, f"action {n}-{m}")
    c = make_client()
    started = time.perf_counter()
    r = c.get("/incidents")
    took = time.perf_counter() - started
    print(f"list of 200 incidents x 10 actions: {took:.2f} s")
    assert r.status_code == 200 and r.text.count("<tr><td>") == 200 and took < 5


# IV-T23
def test_change_forms_live_at_manage_and_land_on_the_overview(make_client, conn, team):
    iid = make(conn, team)
    c = make_client("riya")
    manage = c.get(f"/incidents/{iid}/manage").text
    for form in ("/severity", "/details", "/status", "/lead/claim", "/lead/reassign"):
        assert f'action="/incidents/{iid}{form}"' in manage, form
    assert f'href="/incidents/{iid}">Back to the overview' in manage and "/actions" not in manage
    r = c.post(f"/incidents/{iid}/severity", data={"severity": "Sev1", "csrf_token": csrf_token(c)}, follow_redirects=False)
    assert r.headers["location"] == f"/incidents/{iid}?done=severity"
    page = c.get(r.headers["location"]).text
    assert "Severity changed." in page and "Sev1" in page
    reader = make_client("sam").get(f"/incidents/{iid}/manage").text
    assert "Sign in as a responder to change this incident." in reader and "<form" not in reader.replace('<form method="post" action="/signout"', "")
    assert c.get("/incidents/4242/manage").status_code == 404
