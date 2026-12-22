"""MOD-01 pages. Writes use responder_dep + csrf_dep (XC-03, XC-04, XC-06); reads need no sign-in (D-024)."""
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse

from .. import ui
from ..access import repository as people
from ..access.web import csrf_dep, get_service, responder_dep
from ..access.service import AccessService
from . import domain
from .domain import IncidentClosed, IncidentError, LeadTaken, NotFound, TransitionError
from .service import IncidentService

router = APIRouter()

LIST = ui.template("incident_list.html", """
{% block title %}Incidents{% endblock %}{% block body %}
<h1>Incidents</h1>
{% if person and person.is_responder %}<p><a href="/incidents/new">Declare an incident</a></p>
{% else %}<p class="note">Anyone can read incidents. Sign in as a responder to declare or change them.</p>{% endif %}
{% if incidents %}<table><caption>All incidents</caption>
<tr><th scope="col">ID</th><th scope="col">Title</th><th scope="col">Severity</th><th scope="col">Status</th>
<th scope="col">Lead</th><th scope="col">Fields last changed (UTC)</th></tr>
{% for i in incidents %}<tr><td>{{ i.id }}</td><td><a href="/incidents/{{ i.id }}">{{ i.title }}</a></td>
<td>{{ i.severity }}</td><td>{{ i.status }}</td><td>{{ i.lead_name or "nobody" }}</td><td>{{ i.updated_at }}</td></tr>{% endfor %}
</table>{% else %}<p>No incidents yet.</p>{% endif %}{% endblock %}""")

NEW = ui.template("incident_new.html", """
{% block title %}Declare incident{% endblock %}{% block body %}
<h1>Declare an incident</h1>
{% if error %}<p role="alert">{{ error }}</p>{% endif %}
{% if not (person and person.is_responder) %}<p role="alert">Sign in as a responder to declare an incident.</p>{% else %}
<form method="post" action="/incidents">
<input type="hidden" name="csrf_token" value="{{ token }}">
<p><label for="title">Title</label> <input id="title" name="title" value="{{ f.title }}" size="60" maxlength="200" required autofocus></p>
<p><label for="severity">Severity</label> <select id="severity" name="severity" required>
<option value="">Choose severity</option>{% for s in severities %}<option value="{{ s }}"{% if f.severity == s %} selected{% endif %}>{{ s }}</option>{% endfor %}</select>
<span class="note">Definitions are placeholders until the client supplies them.</span></p>
<p><label for="affected_service">Affected service</label> <input id="affected_service" name="affected_service" value="{{ f.affected_service }}" size="40"> (optional)</p>
<p><label for="impact">Impact</label> <input id="impact" name="impact" value="{{ f.impact }}" size="60"> (optional)</p>
<button type="submit">Declare incident</button></form>{% endif %}{% endblock %}""")

DETAIL = ui.template("incident_detail.html", """
{% block title %}Incident {{ i.id }}{% endblock %}{% block body %}
<h1>Incident {{ i.id }}: {{ i.title }}</h1>
<table><caption>Details</caption>
<tr><th scope="row">Severity</th><td>{{ i.severity }}</td></tr>
<tr><th scope="row">Status</th><td>{{ i.status }}</td></tr>
<tr><th scope="row">Lead</th><td>{{ i.lead_name or "nobody" }}</td></tr>
<tr><th scope="row">Affected service</th><td>{{ i.affected_service or "not recorded" }}</td></tr>
<tr><th scope="row">Impact</th><td>{{ i.impact or "not recorded" }}</td></tr>
<tr><th scope="row">Declared by</th><td>{{ i.declared_by_name }} at {{ i.declared_at }} UTC</td></tr>
<tr><th scope="row">Fields last changed</th><td>{{ i.updated_at }} UTC</td></tr></table>
<p><a href="/incidents/{{ i.id }}/timeline">Timeline and updates</a> | <a href="/incidents/{{ i.id }}/actions">Actions</a></p>
{% if person and person.is_responder and i.status == "closed" %}<p>This incident is closed and can no longer be changed.</p>
{% elif person and person.is_responder %}
<h2>Change this incident</h2>
<form method="post" action="/incidents/{{ i.id }}/severity"><input type="hidden" name="csrf_token" value="{{ token }}">
<label for="sev">Severity</label> <select id="sev" name="severity">{% for s in severities %}<option{% if s == i.severity %} selected{% endif %}>{{ s }}</option>{% endfor %}</select>
<button type="submit">Change severity</button></form>
<form method="post" action="/incidents/{{ i.id }}/details"><input type="hidden" name="csrf_token" value="{{ token }}">
<p><label for="svc">Affected service</label> <input id="svc" name="affected_service" value="{{ i.affected_service }}" size="40"></p>
<p><label for="imp">Impact</label> <input id="imp" name="impact" value="{{ i.impact }}" size="60"></p>
<button type="submit">Save details</button></form>
{% if next_statuses %}<form method="post" action="/incidents/{{ i.id }}/status"><input type="hidden" name="csrf_token" value="{{ token }}">
<label for="st">Move to</label> <select id="st" name="new_status">{% for s in next_statuses %}<option>{{ s }}</option>{% endfor %}</select>
<button type="submit">Change status</button></form>
{% endif %}
{% if not i.lead_name %}<form method="post" action="/incidents/{{ i.id }}/lead/claim"><input type="hidden" name="csrf_token" value="{{ token }}">
<button type="submit">Claim lead</button></form>{% endif %}
<form method="post" action="/incidents/{{ i.id }}/lead/reassign"><input type="hidden" name="csrf_token" value="{{ token }}">
<label for="lead">Set lead to</label> <select id="lead" name="lead_id"><option value="">Nobody</option>
{% for r in responders %}<option value="{{ r.id }}"{% if r.id == i.lead_person_id %} selected{% endif %}>{{ r.name }}</option>{% endfor %}</select>
<button type="submit">Set lead</button></form>
{% else %}<p class="note">Sign in as a responder to change this incident.</p>{% endif %}{% endblock %}""")

CONFIRM = ui.template("incident_confirm.html", """
{% block title %}Confirm close{% endblock %}{% block body %}
<h1>Close incident {{ i.id }}?</h1>
<p role="alert">Closing is final: a closed incident cannot be reopened. Open actions stay open as follow-ups.</p>
<form method="post" action="/incidents/{{ i.id }}/status"><input type="hidden" name="csrf_token" value="{{ token }}">
<input type="hidden" name="new_status" value="closed"><input type="hidden" name="confirm" value="yes">
<button type="submit">Yes, close the incident</button> <a href="/incidents/{{ i.id }}">Cancel</a></form>{% endblock %}""")


def _svc(svc: AccessService) -> IncidentService:
    return IncidentService(svc.conn)


def _fail(e: Exception):
    code = 404 if isinstance(e, NotFound) else 409 if isinstance(e, (TransitionError, LeadTaken, IncidentClosed)) else 400
    return ui.error_html(code, str(e))


def _detail(request, svc, incident_id):
    isvc = _svc(svc)
    i = isvc.get(incident_id)
    responders = [p for p in people.list_active(svc.conn) if p.is_responder]
    return ui.render("incident_detail.html", request, svc, i=i,
                     severities=domain.SEVERITIES, next_statuses=domain.next_statuses(i.status),
                     responders=responders)


@router.get("/")
def home():
    return RedirectResponse("/incidents", status_code=303)


@router.get("/incidents")
def list_incidents(request: Request, svc: AccessService = Depends(get_service)):
    return ui.render("incident_list.html", request, svc, incidents=_svc(svc).list_all())


@router.get("/incidents/new")
def new_form(request: Request, svc: AccessService = Depends(get_service)):
    return ui.render("incident_new.html", request, svc, error=None, severities=domain.SEVERITIES,
                     f={"title": "", "severity": "", "affected_service": "", "impact": ""})


@router.post("/incidents", dependencies=[Depends(csrf_dep)])
def declare(request: Request, title: str = Form(""), severity: str = Form(""),
            affected_service: str = Form(""), impact: str = Form(""),
            person=Depends(responder_dep), svc: AccessService = Depends(get_service)):
    try:
        iid = _svc(svc).declare(person, title, severity, affected_service, impact)
    except IncidentError as e:
        return ui.render("incident_new.html", request, svc, status_code=400, error=str(e),
                         severities=domain.SEVERITIES, f={"title": title, "severity": severity,
                         "affected_service": affected_service, "impact": impact})
    return RedirectResponse(f"/incidents/{iid}?done=declared", status_code=303)


@router.get("/incidents/{incident_id}")
def detail(request: Request, incident_id: int, svc: AccessService = Depends(get_service)):
    try:
        return _detail(request, svc, incident_id)
    except NotFound as e:
        return _fail(e)


def _write(incident_id, op, done, same=None):
    """Run a change, then go back to the incident with a short result message (changed or no change)."""
    try:
        changed = op()
    except IncidentError as e:
        return _fail(e)
    key = done if changed else same
    return RedirectResponse(f"/incidents/{incident_id}" + (f"?done={key}" if key else ""), status_code=303)


@router.post("/incidents/{incident_id}/severity", dependencies=[Depends(csrf_dep)])
def severity(incident_id: int, severity: str = Form(""), person=Depends(responder_dep),
             svc: AccessService = Depends(get_service)):
    return _write(incident_id, lambda: _svc(svc).change_severity(person, incident_id, severity),
                  "severity", "severity-same")


@router.post("/incidents/{incident_id}/details", dependencies=[Depends(csrf_dep)])
def details(incident_id: int, affected_service: str = Form(""), impact: str = Form(""),
            person=Depends(responder_dep), svc: AccessService = Depends(get_service)):
    return _write(incident_id, lambda: _svc(svc).edit_details(person, incident_id, affected_service, impact),
                  "details", "details-same")


@router.post("/incidents/{incident_id}/status", dependencies=[Depends(csrf_dep)])
def status(request: Request, incident_id: int, new_status: str = Form(""), confirm: str = Form(""),
           person=Depends(responder_dep), svc: AccessService = Depends(get_service)):
    if new_status == "closed" and confirm != "yes":          # IC-U03: closing is final
        try:
            i = _svc(svc).get(incident_id)
        except NotFound as e:
            return _fail(e)
        if "closed" not in domain.next_statuses(i.status):
            return _fail(TransitionError(i.status, "closed"))
        return ui.render("incident_confirm.html", request, svc, i=i)
    return _write(incident_id, lambda: _svc(svc).change_status(person, incident_id, new_status), "status")


@router.post("/incidents/{incident_id}/lead/claim", dependencies=[Depends(csrf_dep)])
def claim(incident_id: int, person=Depends(responder_dep), svc: AccessService = Depends(get_service)):
    return _write(incident_id, lambda: _svc(svc).claim_lead(person, incident_id), "claimed")


@router.post("/incidents/{incident_id}/lead/reassign", dependencies=[Depends(csrf_dep)])
def reassign(incident_id: int, lead_id: str = Form(""), person=Depends(responder_dep),
             svc: AccessService = Depends(get_service)):
    try:
        new = int(lead_id) if lead_id.strip() else None
    except ValueError:
        return ui.error_html(400, "invalid lead")
    return _write(incident_id, lambda: _svc(svc).reassign_lead(person, incident_id, new),
                  "lead", "lead-same")
