"""incident-core pages: IC-T14..IC-T18 plus read/write access (modules/incident-core/tests.md)."""
import re

from helpers import csrf_token
from incidentflow.incidents.service import IncidentService
from incidentflow.timeline import service as tl


def declare_via_web(c, **over):
    data = {"title": "Checkout down", "severity": "Sev2", "csrf_token": csrf_token(c)}
    data.update(over)
    return c.post("/incidents", data=data, follow_redirects=False)


def one(conn):
    return IncidentService(conn).list_all()[0]


def test_declare_flow_and_pages(make_client, conn):
    c = make_client("riya")
    r = declare_via_web(c, affected_service="payments")
    assert r.status_code == 303 and r.headers["location"].startswith("/incidents/")
    page = c.get(r.headers["location"]).text
    assert "Checkout down" in page and "payments" in page and "Sev2" in page
    assert "Checkout down" in c.get("/incidents").text


# IC-T14: the actor always comes from the session
def test_forms_cannot_name_another_actor(make_client, conn, team):
    c = make_client("riya")
    declare_via_web(c, declared_by=str(team["sam"].id), actor="Sam", author="Sam")
    inc = one(conn)
    assert inc.declared_by_name == "Riya"
    c.post(f"/incidents/{inc.id}/lead/claim", data={"csrf_token": csrf_token(c), "person_id": str(team["omar"].id)})
    assert one(conn).lead_name == "Riya"
    assert {e.actor_name for e in tl.list_entries(conn, inc.id)} == {"Riya"}


# IC-T15
def test_writes_need_a_valid_token(make_client, conn):
    c = make_client("riya")
    assert c.post("/incidents", data={"title": "x", "severity": "Sev1"}).status_code == 403
    assert c.post("/incidents", data={"title": "x", "severity": "Sev1", "csrf_token": "nope"}).status_code == 403
    assert IncidentService(conn).list_all() == []
    declare_via_web(c)
    iid = one(conn).id
    for path, data in ((f"/incidents/{iid}/severity", {"severity": "Sev1"}),
                       (f"/incidents/{iid}/status", {"new_status": "resolved"}),
                       (f"/incidents/{iid}/lead/claim", {}), (f"/incidents/{iid}/details", {"impact": "x"})):
        assert c.post(path, data=data).status_code == 403
    inc = one(conn)
    assert (inc.severity, inc.status, inc.lead_name, inc.impact) == ("Sev2", "investigating", None, "")


# IC-T16
def test_markup_is_shown_as_text(make_client, conn):
    c = make_client("riya")
    evil = "<script>alert(1)</script>"
    declare_via_web(c, title=evil, affected_service='"><img src=x onerror=alert(2)>', impact=evil)
    iid = one(conn).id
    for page in (c.get("/incidents").text, c.get(f"/incidents/{iid}").text, c.get(f"/incidents/{iid}/timeline").text):
        assert "<script>alert(1)" not in page and "<img src=x" not in page
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in c.get(f"/incidents/{iid}").text


# IC-T17
def test_closing_needs_confirmation(make_client, conn):
    c = make_client("riya")
    declare_via_web(c)
    iid = one(conn).id
    c.post(f"/incidents/{iid}/status", data={"new_status": "resolved", "csrf_token": csrf_token(c)})
    r = c.post(f"/incidents/{iid}/status", data={"new_status": "closed", "csrf_token": csrf_token(c)})
    assert r.status_code == 200 and "cannot be reopened" in r.text and one(conn).status == "resolved"
    r = c.post(f"/incidents/{iid}/status",
               data={"new_status": "closed", "confirm": "yes", "csrf_token": csrf_token(c)}, follow_redirects=False)
    assert r.status_code == 303 and one(conn).status == "closed"
    assert "no longer be changed" in c.get(f"/incidents/{iid}/manage").text


# IC-T18
def test_only_valid_next_statuses_are_offered(make_client, conn):
    c = make_client("riya")
    declare_via_web(c)
    iid = one(conn).id

    def options():
        m = re.search(r'<select id="st"[^>]*>(.*?)</select>', c.get(f"/incidents/{iid}/manage").text, re.S)
        return re.findall(r"<option>(\w+)</option>", m.group(1))
    assert options() == ["mitigating", "resolved"]
    c.post(f"/incidents/{iid}/status", data={"new_status": "resolved", "csrf_token": csrf_token(c)})
    assert options() == ["investigating", "mitigating", "closed"]


def test_invalid_status_move_is_rejected_with_current_status(make_client, conn):
    c = make_client("riya")
    declare_via_web(c)
    iid = one(conn).id
    r = c.post(f"/incidents/{iid}/status", data={"new_status": "closed", "confirm": "yes", "csrf_token": csrf_token(c)})
    assert r.status_code == 409 and "investigating" in r.text and one(conn).status == "investigating"


def test_lead_claim_loser_sees_the_owner(make_client, conn):
    a, b = make_client("riya"), make_client("omar")
    declare_via_web(a)
    iid = one(conn).id
    assert a.post(f"/incidents/{iid}/lead/claim", data={"csrf_token": csrf_token(a)}, follow_redirects=False).status_code == 303
    r = b.post(f"/incidents/{iid}/lead/claim", data={"csrf_token": csrf_token(b)})
    assert r.status_code == 409 and "Riya" in r.text and one(conn).lead_name == "Riya"


def test_anyone_can_read_only_responders_can_write(make_client, conn):
    c = make_client("riya")
    declare_via_web(c)
    iid = one(conn).id
    anon, sam = make_client(), make_client("sam")
    for reader in (anon, sam):
        assert reader.get("/incidents").status_code == 200
        assert reader.get(f"/incidents/{iid}").status_code == 200
        assert reader.get(f"/incidents/{iid}/timeline").status_code == 200
        assert reader.post(f"/incidents/{iid}/severity", data={"severity": "Sev1"}).status_code == 403
    assert "Sign in as a responder" in anon.get(f"/incidents/{iid}").text
    assert one(conn).severity == "Sev2"


def test_declare_validation_keeps_typed_text(make_client, conn):
    c = make_client("riya")
    r = declare_via_web(c, title="Keep me", severity="Sev9")
    assert r.status_code == 400 and "Keep me" in r.text and "severity must be" in r.text
    assert IncidentService(conn).list_all() == []


def test_unknown_incident_is_404(make_client):
    assert make_client().get("/incidents/999").status_code == 404
    assert make_client().get("/incidents/999/timeline").status_code == 404
