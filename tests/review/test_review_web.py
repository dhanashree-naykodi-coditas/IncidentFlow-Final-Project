"""review pages and export: RV-T04, T12, T14, T16..T18, T23, T24, T26, T28 (modules/review/tests.md)."""
import re

import pytest

from helpers import csrf_token
from incidentflow.actions.service import ActionService
from incidentflow.incidents.service import IncidentService
from incidentflow.review.service import get_review

TABLES = ("person", "incident", "timeline_event", "action", "review")
FULL = {"summary": "Checkout was down", "impact": "No orders", "root_cause": "Expired certificate",
        "went_well": "Fast rollback", "went_badly": "No alert"}
SCRIPT = "<script>alert(1)</script>"


def declare(conn, team, status="resolved", title="Checkout down"):
    svc = IncidentService(conn)
    iid = svc.declare(team["riya"], title, "Sev2")
    for s in {"investigating": [], "mitigating": ["mitigating"], "resolved": ["resolved"],
              "closed": ["resolved", "closed"]}[status]:
        svc.change_status(team["riya"], iid, s)
    return iid


def snapshot(conn):
    return {t: [tuple(r) for r in conn.execute(f"SELECT * FROM {t} ORDER BY 1")] for t in TABLES}


def version_in(page):
    return int(re.search(r'name="version" value="(\d+)"', page.text).group(1))


def post(client, iid, path="", **data):
    return client.post(f"/incidents/{iid}/review{path}", data={"csrf_token": csrf_token(client), **data},
                       follow_redirects=False)


# RV-T06, T14: what each kind of visitor sees
def test_review_page_for_each_visitor(make_client, conn, team):
    iid = declare(conn, team)
    anon = make_client().get(f"/incidents/{iid}/review")
    assert anon.status_code == 200 and "not done (not started)" in anon.text
    assert "<textarea" not in anon.text and "Sign in as a responder to write or change the review." in anon.text
    sam = make_client("sam").get(f"/incidents/{iid}/review")
    assert "<textarea" not in sam.text and "Sign in as a responder" in sam.text
    riya = make_client("riya").get(f"/incidents/{iid}/review")
    assert riya.text.count("<textarea") == 5
    for key in ("summary", "impact", "root_cause", "went_well", "went_badly"):
        assert f'<label for="f-{key}">' in riya.text and f'name="{key}"' in riya.text
    assert "Save draft" in riya.text and "Save and mark complete" in riya.text
    assert "causes and learnings, not people or fault" in riya.text and "secrets or personal data" in riya.text
    assert 'name="version" value="0"' in riya.text


# RV-T04 (page side)
def test_no_form_while_the_incident_is_still_going(make_client, conn, team):
    iid = declare(conn, team, "investigating")
    page = make_client("riya").get(f"/incidents/{iid}/review")
    assert "<textarea" not in page.text and "A review can be written once the incident is resolved or closed." in page.text
    r = post(make_client("riya"), iid, summary="early")
    assert r.status_code == 409 and "resolved or closed" in r.text and "early" in r.text    # typed text given back
    assert get_review(conn, iid) is None


# save, complete, reopen through the pages
def test_save_complete_reopen_flow(make_client, conn, team):
    iid = declare(conn, team)
    c = make_client("riya")
    r = post(c, iid, version="0", submit_as="draft", **FULL)
    assert r.status_code == 303 and r.headers["location"] == f"/incidents/{iid}/review?done=review-saved"
    page = c.get(r.headers["location"])
    assert "Review saved." in page.text and "in progress" in page.text and "Checkout was down" in page.text
    assert version_in(page) == 1
    r = post(c, iid, version="1", submit_as="draft", **FULL)                       # nothing changed
    assert r.headers["location"].endswith("review-same")
    r = post(c, iid, version="1", submit_as="complete", **FULL)
    assert r.headers["location"].endswith("review-completed")
    page = c.get(r.headers["location"])
    assert "Review marked complete." in page.text and "<strong>complete</strong>" in page.text
    assert "<textarea" not in page.text and "Reopen the review for changes" in page.text
    r = post(c, iid, "/reopen", version=str(version_in(page)))
    assert r.headers["location"].endswith("review-reopened")
    page = c.get(r.headers["location"])
    assert "Review reopened for changes." in page.text and page.text.count("<textarea") == 5
    tl_page = c.get(f"/incidents/{iid}/timeline")
    assert "Review marked complete" in tl_page.text and "Review reopened for changes" in tl_page.text


def test_reopening_a_review_that_is_not_complete_is_not_an_error(make_client, conn, team):
    iid = declare(conn, team)
    c = make_client("riya")
    post(c, iid, version="0", **FULL)
    assert post(c, iid, "/reopen", version="1").headers["location"].endswith("review-reopen-same")


# the form shows again with the typed text when it is refused
def test_validation_errors_keep_the_typed_text(make_client, conn, team):
    iid = declare(conn, team)
    c = make_client("riya")
    r = post(c, iid, version="0", summary="x" * 5001, root_cause="why")
    assert r.status_code == 400 and "summary is too long" in r.text and 'role="alert"' in r.text
    assert "x" * 5001 in r.text and "why" in r.text and r.text.count("<textarea") == 5
    r = post(c, iid, version="0", submit_as="complete", summary="only summary")
    assert r.status_code == 400 and "root cause" in r.text and "only summary" in r.text
    r = post(c, iid, version="0", submit_as="draft")
    assert r.status_code == 400 and "nothing to save" in r.text
    assert get_review(conn, iid) is None


# RV-T12
def test_conflict_page_names_who_saved_first_and_keeps_the_text(make_client, conn, team):
    iid = declare(conn, team)
    riya, omar = make_client("riya"), make_client("omar")
    post(riya, iid, version="0", summary="start")
    stale = version_in(omar.get(f"/incidents/{iid}/review"))
    post(riya, iid, version=str(stale), summary="riya was first")
    r = post(omar, iid, version=str(stale), summary="omar typed a long careful root cause", root_cause="the cause")
    assert r.status_code == 409 and "Riya saved this review first" in r.text
    assert "omar typed a long careful root cause" in r.text and "the cause" in r.text
    assert get_review(conn, iid).summary == "riya was first"
    r = post(omar, iid, "/reopen", version=str(stale))
    assert r.status_code == 409 and "saved this review first" in r.text


# RV-T14 / T16: access and tokens
def test_writes_need_a_responder_and_a_token(make_client, conn, team):
    iid = declare(conn, team)
    before = snapshot(conn)
    sam = make_client("sam")
    assert post(sam, iid, version="0", **FULL).status_code == 403
    anon = make_client()
    r = anon.post(f"/incidents/{iid}/review", data={"csrf_token": "x", "summary": "typed text kept", "root_cause": "r"})
    assert r.status_code == 403 and "Sign in" in r.text and "typed text kept" in r.text   # ended session gives the text back
    riya = make_client("riya")
    for data in ({"summary": "s"}, {"summary": "s", "csrf_token": "wrong"}):
        assert riya.post(f"/incidents/{iid}/review", data=data).status_code == 403
        assert riya.post(f"/incidents/{iid}/review/reopen", data=data).status_code == 403
    assert snapshot(conn) == before


def test_identity_in_the_form_is_ignored(make_client, conn, team):
    iid = declare(conn, team)
    c = make_client("riya")
    post(c, iid, version="0", updated_by=str(team["omar"].id), completed_by=str(team["omar"].id),
         actor="Omar", created_by=str(team["omar"].id), **FULL)
    r = get_review(conn, iid)
    assert (r.updated_by_name, r.created_by) == ("Riya", team["riya"].id)


# RV-T17: markup is shown as text everywhere
def test_markup_is_shown_as_text(make_client, conn, team):
    iid = declare(conn, team, title=SCRIPT)
    ActionService(conn).create_action(team["riya"], iid, SCRIPT)
    c = make_client("riya")
    post(c, iid, version="0", **{k: SCRIPT + " " + k for k in FULL})
    for path in (f"/incidents/{iid}/review", f"/incidents/{iid}"):
        page = c.get(path)
        assert SCRIPT not in page.text and "&lt;script&gt;" in page.text, path
    post(c, iid, "/reopen", version="1")
    complete = post(c, iid, version="1", submit_as="complete", **{k: SCRIPT for k in FULL})
    page = c.get(f"/incidents/{iid}/review")
    assert SCRIPT not in page.text and "&lt;script&gt;" in page.text                       # read-only view too
    err = post(c, iid, version="0", **{k: SCRIPT for k in FULL})
    assert SCRIPT not in err.text and "&lt;script&gt;" in err.text                            # error page


# RV-T18
def test_follow_ups_are_the_incidents_actions(make_client, conn, team):
    iid = declare(conn, team, "closed")
    acts = ActionService(conn)
    late = acts.create_action(team["riya"], iid, "Fix alert", due_date="2020-01-01")
    nobody = acts.create_action(team["riya"], iid, "Write runbook", owner_me=False)
    done = acts.create_action(team["omar"], iid, "Renew certificate")
    acts.set_status(team["omar"], done, "done")
    page = make_client().get(f"/incidents/{iid}/review").text
    assert "follow-ups still to do" in page
    assert page.index("Fix alert") < page.index("Write runbook") < page.index("Renew certificate")   # open first, due date first
    assert "(Overdue)" in page and "nobody yet" in page and f'href="/actions/{late}"' in page
    assert f'href="/incidents/{iid}/actions"' in page


# RV-T19 (page side)
def test_reopened_incident_says_so(make_client, conn, team):
    iid = declare(conn, team)
    c = make_client("riya")
    post(c, iid, version="0", submit_as="complete", **FULL)
    IncidentService(conn).change_status(team["riya"], iid, "investigating")
    page = c.get(f"/incidents/{iid}/review")
    assert "<strong>complete</strong>" in page.text and "The incident is open again" in page.text
    assert "Reopen the review" not in page.text and "<textarea" not in page.text


# RV-T23
def test_export_headers_and_download(make_client, conn, team):
    iid = declare(conn, team, title=SCRIPT)
    c = make_client()
    r = c.get(f"/incidents/{iid}/export.txt")
    assert r.status_code == 200 and r.headers["content-type"] == "text/plain; charset=utf-8"
    assert r.headers["x-content-type-options"] == "nosniff" and "content-disposition" not in r.headers
    assert r.text.startswith(f"INCIDENT {iid}: {SCRIPT}") and "<html" not in r.text.lower()
    d = c.get(f"/incidents/{iid}/export.txt?download=1")
    assert d.headers["content-disposition"] == f'attachment; filename="incident-{iid}.txt"'
    assert d.text.split("\n")[2:] == r.text.split("\n")[2:]       # the same content; only the download header differs


# RV-T24
@pytest.mark.parametrize("bad", ["999", "99999999999999999999", "0", "-1"])
def test_unknown_or_huge_ids(make_client, bad):
    c = make_client("riya")
    for path in (f"/incidents/{bad}/review", f"/incidents/{bad}/export.txt"):
        r = c.get(path)
        assert r.status_code == 404 and "not found" in r.text, path
    assert post(c, bad, version="0", **FULL).status_code == 404
    assert post(c, bad, "/reopen", version="0").status_code == 404


# RV-T25 (page side)
def test_reading_pages_writes_nothing(make_client, conn, team):
    iid = declare(conn, team)
    post(make_client("riya"), iid, version="0", **FULL)
    before = snapshot(conn)
    c = make_client("sam")
    for path in (f"/incidents/{iid}/review", f"/incidents/{iid}/export.txt", f"/incidents/{iid}"):
        assert c.get(path).status_code == 200
    assert snapshot(conn) == before


# RV-T26
def test_overview_shows_review_state_and_links(make_client, conn, team):
    iid = declare(conn, team)
    anon = make_client()
    page = anon.get(f"/incidents/{iid}").text
    assert "not done (not started)" in page and f'href="/incidents/{iid}/review"' in page
    assert f'href="/incidents/{iid}/export.txt"' in page and "<form" not in page and "<button" not in page
    c = make_client("riya")
    post(c, iid, version="0", **FULL)
    assert "not done (in progress)" in anon.get(f"/incidents/{iid}").text
    post(c, iid, version="1", submit_as="complete", **FULL)
    assert re.search(r"<th scope=\"row\">Review</th><td>complete \(", anon.get(f"/incidents/{iid}").text)


# RV-T28
def test_page_structure(make_client, conn, team):
    iid = declare(conn, team)
    page = make_client("riya").get(f"/incidents/{iid}/review").text
    assert page.count("<h1>") == 1 and page.count("<h2>") >= 3
    assert page.count("<label") == 5 and 'aria-describedby="g-summary"' in page
    assert "<button" in page and "placeholder" not in page and "style=" not in page
    assert re.findall(r"<script(?![^>]*\bsrc=)", page) == [] and page.count("<script") == 1      # one external script, none inline


def test_closed_incident_review_page_is_editable_for_responders(make_client, conn, team):
    iid = declare(conn, team, "closed")
    assert make_client("riya").get(f"/incidents/{iid}/review").text.count("<textarea") == 5
    assert post(make_client("riya"), iid, version="0", **FULL).status_code == 303


# RV-T32 (RV-CR-02): a draft on an incident that is open again says why there is no form
def test_draft_on_a_reopened_incident_says_why(make_client, conn, team):
    iid = declare(conn, team)
    c = make_client("riya")
    post(c, iid, version="0", summary="draft text")
    IncidentService(conn).change_status(team["riya"], iid, "investigating")
    page = c.get(f"/incidents/{iid}/review")
    assert "<textarea" not in page.text and "draft text" in page.text
    assert "The incident is open again. The review can be changed once the incident is resolved." in page.text


# RV-T33 (RV-CR-03): the typed text given back is whole when line breaks count twice in the browser
def test_conflict_page_gives_back_the_whole_text(make_client, conn, team):
    iid = declare(conn, team)
    c = make_client("riya")
    post(c, iid, version="0", summary="start")
    text = "line\r\n" * 900            # 4,500 characters for the server, 5,400 as sent by a browser
    r = post(c, iid, version="0", summary=text)                                   # stale on purpose
    assert r.status_code == 409 and r.text.count("line") == 900
    assert post(c, iid, version="1", summary=text).status_code == 303             # and it was a valid text


# RV-T34 (RV-CR-04): every field has a remaining-characters count, bound by the shared script
def test_character_counters(make_client, conn, team):
    iid = declare(conn, team)
    c = make_client("riya")
    page = c.get(f"/incidents/{iid}/review").text
    assert page.count("data-counter") == 5 and page.count('src="/static/counter.js"') == 1
    for key in ("summary", "impact", "root_cause", "went_well", "went_badly"):
        assert f'id="count-f-{key}"' in page and f'id="count-sr-f-{key}"' in page
    assert "Up to 5000 characters." in page
    js = c.get("/static/counter.js")
    assert "textarea[data-counter]" in js.text and "getElementById('text')" in js.text      # the update box still works
    assert c.get(f"/incidents/{iid}/timeline").text.count('src="/static/counter.js"') == 1


# RV-T30 (page side)
def test_control_characters_are_refused_on_the_page(make_client, conn, team):
    iid = declare(conn, team)
    c = make_client("riya")
    r = post(c, iid, version="0", summary="ok", root_cause="bad \x1b[2J here")
    assert r.status_code == 400 and "root cause contains control characters" in r.text and "ok" in r.text
    assert get_review(conn, iid) is None
