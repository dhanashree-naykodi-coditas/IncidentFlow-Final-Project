"""MOD-03 pages. Posting uses responder_dep + csrf_dep; reading needs no sign-in (D-024)."""
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse

from .. import ui
from ..access.service import AccessService
from ..access.web import csrf_dep, get_service, responder_dep
from ..incidents import repository as incidents
from . import service as timeline
from .service import MAX_UPDATE, UpdateRejected

router = APIRouter()

PAGE = ui.template("timeline.html", """
{% block title %}Timeline for incident {{ incident.id }}{% endblock %}{% block body %}
<h1>Timeline: incident {{ incident.id }}, {{ incident.title }}</h1>
<p><a href="/incidents/{{ incident.id }}">Back to the incident</a> | Last updated: {{ last_updated }} UTC</p>
{% if error %}<p role="alert">{{ error }}</p>{% endif %}
{% if incident.status == "closed" %}<p>This incident is closed, so updates cannot be posted.</p>
{% elif person and person.is_responder %}
<form method="post" action="/incidents/{{ incident.id }}/updates">
<input type="hidden" name="csrf_token" value="{{ token }}">
<p><label for="text">New update</label><br>
<textarea id="text" name="text" rows="4" cols="70" maxlength="{{ max_update }}" required autofocus aria-describedby="hint">{{ text }}</textarea></p>
<p id="hint" class="note">Up to {{ max_update }} characters. Do not paste secrets or personal data.
<span id="count" aria-live="polite"></span></p>
<button type="submit">Post update</button></form>
<script>var t=document.getElementById('text'),c=document.getElementById('count');
function u(){c.textContent=' '+({{ max_update }}-t.value.length)+' characters left';}t.addEventListener('input',u);u();</script>
{% else %}<p class="note">Sign in as a responder to post updates.</p>{% endif %}
<table><caption>Entries, oldest first; times are UTC</caption>
<tr><th scope="col">Time (UTC)</th><th scope="col">Type</th><th scope="col">By</th><th scope="col">What happened</th></tr>
{% for e in entries %}<tr><td>{{ e.occurred_at }}</td><td>{{ e.event_type }}</td><td>{{ e.actor_name }}</td>
<td>{{ describe(e) }}</td></tr>{% endfor %}</table>{% endblock %}""")


def _page(request, svc, incident_id, error=None, text="", status_code=200):
    inc = incidents.get(svc.conn, incident_id)
    if inc is None:
        return ui.error_html(404, "incident not found")
    return ui.render("timeline.html", request, svc, status_code=status_code, incident=inc, error=error, text=text,
                     entries=timeline.list_entries(svc.conn, incident_id),
                     last_updated=timeline.last_updated(svc.conn, incident_id),
                     max_update=MAX_UPDATE, describe=timeline.describe)


@router.get("/incidents/{incident_id}/timeline")
def show(request: Request, incident_id: int, svc: AccessService = Depends(get_service)):
    return _page(request, svc, incident_id)


@router.post("/incidents/{incident_id}/updates", dependencies=[Depends(csrf_dep)])
def post_update(request: Request, incident_id: int, text: str = Form(""),
                person=Depends(responder_dep), svc: AccessService = Depends(get_service)):
    try:
        timeline.post_update(svc.conn, person, incident_id, text)
    except UpdateRejected as e:
        if str(e) == "incident not found":
            return ui.error_html(404, str(e))
        return _page(request, svc, incident_id, error=str(e), text=text, status_code=400)
    return RedirectResponse(f"/incidents/{incident_id}/timeline#text", status_code=303)
