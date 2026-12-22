"""timeline pages: TL-T13..TL-T17 plus form behaviour (modules/timeline/tests.md)."""
from helpers import csrf_token
from incidentflow.incidents.service import IncidentService
from incidentflow.timeline import service as tl


def make_incident(conn, team):
    return IncidentService(conn).declare(team["riya"], "Checkout down", "Sev2")


def post(c, iid, text, **extra):
    return c.post(f"/incidents/{iid}/updates", data={"text": text, "csrf_token": csrf_token(c), **extra},
                  follow_redirects=False)


def test_post_update_flow(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("omar")
    r = post(c, iid, "Rolled back the deploy")
    assert r.status_code == 303 and r.headers["location"].endswith("/timeline?done=posted#text")
    page = c.get(f"/incidents/{iid}/timeline").text
    assert "Rolled back the deploy" in page and "Omar" in page and "Last status update" in page
    assert "do not paste secrets" in page.lower() and 'src="/static/counter.js"' in page


# TL-T13
def test_author_comes_from_session(make_client, conn, team):
    iid = make_incident(conn, team)
    post(make_client("omar"), iid, "hello", author="Sam", actor_name="Sam", person_id=str(team["sam"].id))
    assert tl.list_entries(conn, iid)[-1].actor_name == "Omar"


# TL-T14
def test_update_needs_valid_token(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("omar")
    assert c.post(f"/incidents/{iid}/updates", data={"text": "x"}).status_code == 403
    assert c.post(f"/incidents/{iid}/updates", data={"text": "x", "csrf_token": "bad"}).status_code == 403
    assert make_client().post(f"/incidents/{iid}/updates", data={"text": "x"}).status_code == 403
    assert len(tl.list_entries(conn, iid)) == 1


# TL-T15
def test_markup_in_updates_is_text(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("omar")
    post(c, iid, "<script>alert(1)</script><b>bold</b>")
    page = c.get(f"/incidents/{iid}/timeline").text
    assert "<script>alert(1)" not in page and "<b>bold</b>" not in page
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in page


# TL-T16
def test_closed_incident_shows_no_form_and_reason(make_client, conn, team):
    iid = make_incident(conn, team)
    s = IncidentService(conn)
    s.change_status(team["riya"], iid, "resolved"); s.change_status(team["riya"], iid, "closed")
    c = make_client("omar")
    page = c.get(f"/incidents/{iid}/timeline").text
    assert "<textarea" not in page and "closed, so updates cannot be posted" in page
    r = post(c, iid, "late")
    assert r.status_code == 400 and "closed" in r.text and len(tl.list_entries(conn, iid)) == 3


# TL-T17
def test_timeline_is_readable_without_signing_in(make_client, conn, team):
    iid = make_incident(conn, team)
    anon = make_client()
    r = anon.get(f"/incidents/{iid}/timeline")
    assert r.status_code == 200 and "Declared as Sev2" in r.text and "Sign in as a responder to post updates" in r.text
    assert "<textarea" not in r.text
    sam = make_client("sam")
    assert "<textarea" not in sam.get(f"/incidents/{iid}/timeline").text
    assert post(sam, iid, "hi").status_code == 403


def test_too_long_update_keeps_text_and_shows_error(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("omar")
    r = c.post(f"/incidents/{iid}/updates", data={"text": "y" * 2001, "csrf_token": csrf_token(c)})
    assert r.status_code == 400 and "at most 2000" in r.text and len(tl.list_entries(conn, iid)) == 1


def test_times_are_labelled_utc_and_ordered(make_client, conn, team):
    iid = make_incident(conn, team)
    c = make_client("omar")
    post(c, iid, "one"); post(c, iid, "two")
    page = c.get(f"/incidents/{iid}/timeline").text
    assert "Time (UTC)" in page and page.index(">one<") < page.index(">two<")
