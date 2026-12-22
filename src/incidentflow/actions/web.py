"""MOD-02 pages. Writes use responder_dep + csrf_dep (XC-03, XC-04, XC-06); reads need no sign-in (D-024)."""
from datetime import date

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse

from .. import ui
from ..access import repository as people
from ..access.service import AccessService
from ..access.web import csrf_dep, get_service, responder_dep
from ..db import utcnow
from ..incidents import repository as incidents
from . import domain, service as actions
from .domain import ActionError, NotFound, OwnerTaken
from .service import ActionService

router = APIRouter()

LIST = ui.template("action_list.html", """
{% block title %}Actions for incident {{ incident.id }}{% endblock %}{% block body %}
<h1>Actions: incident {{ incident.id }}, {{ incident.title }}</h1>
<p><a href="/incidents/{{ incident.id }}">Back to the incident</a> | <a href="/incidents/{{ incident.id }}/timeline">Timeline</a></p>
{% if incident.status == "closed" %}<p class="note">Incident is closed. Actions stay open as follow-ups.</p>{% endif %}
{% if rows %}<table><caption>Actions, open first; dates are UTC</caption>
<tr><th scope="col">Action</th><th scope="col">Status</th><th scope="col">Owner</th><th scope="col">Due</th><th scope="col">What you can do</th></tr>
{% for a, overdue in rows %}<tr><td><a href="/actions/{{ a.id }}">{{ a.title }}</a></td><td>{{ a.status }}</td>
<td>{{ a.owner_name or "nobody yet" }}</td><td>{% if a.due_date %}{{ a.due_date }}{% if overdue %} (Overdue){% endif %}{% else %}none{% endif %}</td>
<td>{% if person and person.is_responder %}
{% if not a.owner_name %}<form method="post" action="/actions/{{ a.id }}/claim"><input type="hidden" name="csrf_token" value="{{ token }}">
<button type="submit" aria-label="Claim: {{ a.title }}">Claim</button></form>{% endif %}
<form method="post" action="/actions/{{ a.id }}/status"><input type="hidden" name="csrf_token" value="{{ token }}">
{% if a.status == "open" %}<input type="hidden" name="new_status" value="done"><button type="submit" aria-label="Mark done: {{ a.title }}">Mark done</button>
{% else %}<input type="hidden" name="new_status" value="open"><button type="submit" aria-label="Reopen: {{ a.title }}">Reopen</button>{% endif %}</form>
{% else %}<span class="note">Sign in as a responder to change</span>{% endif %}</td></tr>{% endfor %}
</table>{% else %}<p>No actions yet.</p>{% endif %}
{% if person and person.is_responder %}
<h2>Add an action</h2>
<form method="post" action="/incidents/{{ incident.id }}/actions"><input type="hidden" name="csrf_token" value="{{ token }}">
{% if error %}<p role="alert">{{ error }}</p>{% endif %}
<p><label for="title">Action</label> <input id="title" name="title" value="{{ f.title }}" size="60" maxlength="200" required></p>
<p><label for="owner">Owner</label> <select id="owner" name="owner"><option value="me"{% if f.owner != "nobody" %} selected{% endif %}>Me</option>
<option value="nobody"{% if f.owner == "nobody" %} selected{% endif %}>Nobody yet</option></select></p>
<p><label for="due_date">Due date</label> <input id="due_date" name="due_date" type="date" value="{{ f.due_date }}"> (optional)</p>
<p class="note">Do not paste secrets or personal data.</p>
<button type="submit">Add action</button></form>
{% else %}<p class="note">Sign in as a responder to add or change actions.</p>{% endif %}{% endblock %}""")

DETAIL = ui.template("action_detail.html", """
{% block title %}Action {{ a.id }}{% endblock %}{% block body %}
<h1>Action {{ a.id }}: {{ a.title }}</h1>
<p><a href="/incidents/{{ a.incident_id }}/actions">Back to the actions of incident {{ a.incident_id }}</a></p>
<table><caption>Details</caption>
<tr><th scope="row">Status</th><td>{{ a.status }}</td></tr>
<tr><th scope="row">Owner</th><td>{{ a.owner_name or "nobody yet" }}</td></tr>
<tr><th scope="row">Due</th><td>{% if a.due_date %}{{ a.due_date }}{% if overdue %} (Overdue){% endif %}{% else %}none{% endif %}</td></tr>
<tr><th scope="row">Created</th><td>{{ a.created_by_name }} at {{ a.created_at }} UTC</td></tr>
<tr><th scope="row">Last changed</th><td>{{ a.updated_at }} UTC</td></tr></table>
{% if error %}<p role="alert">{{ error }}</p>{% endif %}
{% if person and person.is_responder %}
<h2>Change this action</h2>
<form method="post" action="/actions/{{ a.id }}/owner"><input type="hidden" name="csrf_token" value="{{ token }}">
<label for="owner">Set owner to</label> <select id="owner" name="owner_id"><option value="">Nobody yet</option>
{% for r in responders %}<option value="{{ r.id }}"{% if r.id == a.owner_person_id %} selected{% endif %}>{{ r.name }}</option>{% endfor %}</select>
<button type="submit">Set owner</button></form>
<form method="post" action="/actions/{{ a.id }}/details"><input type="hidden" name="csrf_token" value="{{ token }}">
<p><label for="title">Action</label> <input id="title" name="title" value="{{ a.title }}" size="60" maxlength="200" required></p>
<p><label for="due_date">Due date</label> <input id="due_date" name="due_date" type="date" value="{{ a.due_date or '' }}"> (optional; empty clears it)</p>
<p class="note">Do not paste secrets or personal data.</p>
<button type="submit">Save changes</button></form>
{% else %}<p class="note">Sign in as a responder to change this action.</p>{% endif %}{% endblock %}""")


def _svc(svc: AccessService) -> ActionService:
    return ActionService(svc.conn)


def _today() -> date:
    return utcnow().date()


def _fail(e: Exception):
    code = 404 if isinstance(e, NotFound) else 409 if isinstance(e, OwnerTaken) else 400
    return ui.error_html(code, str(e))


def _list_page(request, svc, incident, status_code=200, error=None, f=None):
    today = _today()
    rows = [(a, domain.is_overdue(a.status, a.due_date, today)) for a in actions.list_for_incident(svc.conn, incident.id)]
    return ui.render("action_list.html", request, svc, status_code=status_code, incident=incident, rows=rows,
                     error=error, f=f or {"title": "", "owner": "me", "due_date": ""})


def _go(url, done, same=None, changed=True):
    key = done if changed else same
    return RedirectResponse(url + (f"?done={key}" if key else ""), status_code=303)


@router.get("/incidents/{incident_id}/actions")
def list_page(request: Request, incident_id: int, svc: AccessService = Depends(get_service)):
    incident = incidents.get(svc.conn, incident_id)
    if incident is None:
        return ui.error_html(404, "incident not found")
    return _list_page(request, svc, incident)


@router.post("/incidents/{incident_id}/actions", dependencies=[Depends(csrf_dep)])
def create(request: Request, incident_id: int, title: str = Form(""), owner: str = Form("me"),
           due_date: str = Form(""), person=Depends(responder_dep), svc: AccessService = Depends(get_service)):
    try:
        _svc(svc).create_action(person, incident_id, title, due_date, owner_me=(owner != "nobody"))
    except NotFound as e:
        return _fail(e)
    except ActionError as e:
        incident = incidents.get(svc.conn, incident_id)
        return _list_page(request, svc, incident, 400, str(e), {"title": title, "owner": owner, "due_date": due_date})
    return _go(f"/incidents/{incident_id}/actions", "action-created")


@router.get("/actions/{action_id}")
def detail(request: Request, action_id: int, svc: AccessService = Depends(get_service)):
    try:
        a = _svc(svc).get(action_id)
    except NotFound as e:
        return _fail(e)
    responders = [p for p in people.list_active(svc.conn) if p.is_responder]
    return ui.render("action_detail.html", request, svc, a=a, responders=responders, error=None,
                     overdue=domain.is_overdue(a.status, a.due_date, _today()))


@router.post("/actions/{action_id}/claim", dependencies=[Depends(csrf_dep)])
def claim(action_id: int, person=Depends(responder_dep), svc: AccessService = Depends(get_service)):
    s = _svc(svc)
    try:
        s.claim_action(person, action_id)
        a = s.get(action_id)
    except ActionError as e:
        return _fail(e)
    return _go(f"/incidents/{a.incident_id}/actions", "action-claimed")


@router.post("/actions/{action_id}/status", dependencies=[Depends(csrf_dep)])
def status(action_id: int, new_status: str = Form(""), person=Depends(responder_dep),
           svc: AccessService = Depends(get_service)):
    s = _svc(svc)
    try:
        changed = s.set_status(person, action_id, new_status)
        a = s.get(action_id)
    except ActionError as e:
        return _fail(e)
    return _go(f"/incidents/{a.incident_id}/actions", "action-status", "action-status-same", changed)


@router.post("/actions/{action_id}/owner", dependencies=[Depends(csrf_dep)])
def owner(action_id: int, owner_id: str = Form(""), person=Depends(responder_dep),
          svc: AccessService = Depends(get_service)):
    try:
        new = int(owner_id) if owner_id.strip() else None
    except ValueError:
        return ui.error_html(400, "invalid owner")
    try:
        changed = _svc(svc).reassign_action(person, action_id, new)
    except ActionError as e:
        return _fail(e)
    return _go(f"/actions/{action_id}", "action-owner", "action-owner-same", changed)


@router.post("/actions/{action_id}/details", dependencies=[Depends(csrf_dep)])
def details(request: Request, action_id: int, title: str = Form(""), due_date: str = Form(""),
            person=Depends(responder_dep), svc: AccessService = Depends(get_service)):
    s = _svc(svc)
    try:
        changed = s.edit_action(person, action_id, title, due_date)
    except NotFound as e:
        return _fail(e)
    except ActionError as e:
        a = s.get(action_id)
        responders = [p for p in people.list_active(svc.conn) if p.is_responder]
        return ui.render("action_detail.html", request, svc, status_code=400, a=a, responders=responders,
                         error=str(e), overdue=domain.is_overdue(a.status, a.due_date, _today()))
    return _go(f"/actions/{action_id}", "action-edited", "action-edited-same", changed)
