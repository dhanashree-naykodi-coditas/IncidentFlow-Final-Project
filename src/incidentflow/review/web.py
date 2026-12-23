"""MOD-05 pages. Writes use responder_dep + csrf_dep (XC-03, XC-04, XC-06); reading and the export need no
sign-in (D-024). The form never carries an identity: the actor is the signed-in person (XC-03)."""
from datetime import date

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse, Response

from .. import ui
from ..access.service import AccessService
from ..access.web import COOKIE, csrf_dep, get_service, responder_dep
from ..actions import domain as action_domain
from ..actions import service as actions
from ..db import utcnow
from ..incidents import repository as incidents
from . import domain, repository as repo
from .domain import Conflict, NotFound, NotWritable, ReviewError
from .service import ReviewService

router = APIRouter()

PAGE = ui.template("review_page.html", """
{% block title %}Review of incident {{ i.id }}{% endblock %}{% block body %}
<h1>Review: incident {{ i.id }}, {{ i.title }}</h1>
<p><a href="/incidents/{{ i.id }}">Back to the incident</a> | <a href="/incidents/{{ i.id }}/export.txt">Export as text</a> |
<a href="/incidents/{{ i.id }}/export.txt?download=1">Download as a text file</a></p>
<h2>State</h2>
<p>Review: <strong>{{ state_text }}</strong> (the incident is {{ i.status }}).</p>
{% if review %}<p>Last saved by {{ review.updated_by_name }} at {{ review.updated_at }} UTC.
{% if review.status == "complete" %}Completed by {{ review.completed_by_name }} at {{ review.completed_at }} UTC.{% endif %}</p>{% endif %}
{% if error %}<p role="alert">{{ error }}</p>{% endif %}
{% if editable %}
<h2>Write the review</h2>
<p class="note">Describe causes and learnings, not people or fault. Do not paste secrets or personal data.</p>
<form method="post" action="/incidents/{{ i.id }}/review"><input type="hidden" name="csrf_token" value="{{ token }}">
<input type="hidden" name="version" value="{{ version }}">
{% for key, label, guide in fields %}<p><label for="f-{{ key }}">{{ label }}</label><br>
<span class="note" id="g-{{ key }}">{{ guide }} Up to {{ max_field }} characters.
<span id="count-f-{{ key }}"></span><span id="count-sr-f-{{ key }}" class="sr-only" aria-live="polite"></span></span><br>
<textarea id="f-{{ key }}" name="{{ key }}" rows="6" cols="80" maxlength="{{ max_field }}" data-counter aria-describedby="g-{{ key }}">{{ f[key] }}</textarea></p>
{% endfor %}<p class="note">Summary and root cause must be filled in before the review can be marked complete.</p>
<button type="submit" name="submit_as" value="draft">Save draft</button>
<button type="submit" name="submit_as" value="complete">Save and mark complete</button></form>
<script src="/static/counter.js" defer></script>
{% else %}
<h2>The review</h2>
{% for key, label, guide in fields %}<h3>{{ label }}</h3>
{% if f[key] %}<div class="pre">{{ f[key] }}</div>{% else %}<p class="note">(empty)</p>{% endif %}{% endfor %}
{% if reopenable %}<form method="post" action="/incidents/{{ i.id }}/review/reopen"><input type="hidden" name="csrf_token" value="{{ token }}">
<input type="hidden" name="version" value="{{ version }}"><button type="submit">Reopen the review for changes</button></form>
{% elif review and not writable %}<p class="note">The incident is open again. The review can be changed once the incident is resolved.</p>
{% elif not review and not writable %}<p class="note">A review can be written once the incident is resolved or closed.</p>
{% elif not (person and person.is_responder) %}<p class="note">Sign in as a responder to write or change the review.</p>{% endif %}
{% endif %}
<h2>Follow-ups: the incident's actions</h2>
{% if rows %}<table><caption>Actions, open ones are follow-ups still to do; dates are UTC</caption>
<tr><th scope="col">Action</th><th scope="col">Status</th><th scope="col">Owner</th><th scope="col">Due</th></tr>
{% for a, overdue in rows %}<tr><td><a href="/actions/{{ a.id }}">{{ a.title }}</a></td><td>{{ a.status }}</td>
<td>{{ a.owner_name or "nobody yet" }}</td><td>{% if a.due_date %}{{ a.due_date }}{% if overdue %} (Overdue){% endif %}{% else %}none{% endif %}</td></tr>{% endfor %}</table>
{% else %}<p>No actions yet.</p>{% endif %}
<p><a href="/incidents/{{ i.id }}/actions">Add or change actions</a></p>{% endblock %}""")


def _svc(svc: AccessService) -> ReviewService:
    return ReviewService(svc.conn)


def _today() -> date:
    return utcnow().date()


def _draft(request: Request) -> dict:
    return getattr(request.state, "draft", None) or {}


def _page(request, svc, incident, status_code=200, error=None, typed=None, version=None):
    review = repo.get(svc.conn, incident.id)
    writable = domain.can_write(incident.status)
    complete = review is not None and review.status == "complete"
    person = svc.current_person(request.cookies.get(COOKIE))
    responder = bool(person and person.is_responder and person.active)
    editable = responder and writable and not complete
    f = typed if typed is not None else (review.fields() if review else {k: "" for k in domain.FIELDS})
    today = _today()
    rows = [(a, action_domain.is_overdue(a.status, a.due_date, today))
            for a in actions.list_for_incident(svc.conn, incident.id)]
    return ui.render("review_page.html", request, svc, status_code=status_code, i=incident, review=review,
                     state_text=domain.state_words(domain.state_of(review)), writable=writable, editable=editable,
                     reopenable=responder and writable and complete, f=f, error=error, rows=rows,
                     version=version if version is not None else (review.version if review else 0),
                     fields=[(k, domain.LABELS[k], domain.GUIDES[k]) for k in domain.FIELDS],
                     max_field=domain.MAX_FIELD)


def _go(incident_id, key):
    return RedirectResponse(f"/incidents/{incident_id}/review?done={key}", status_code=303)


@router.get("/incidents/{incident_id}/review")
def review_page(request: Request, incident_id: int, svc: AccessService = Depends(get_service)):
    incident = incidents.get(svc.conn, incident_id)
    if incident is None:
        return ui.error_html(404, "incident not found")
    return _page(request, svc, incident)


@router.post("/incidents/{incident_id}/review", dependencies=[Depends(csrf_dep)])
def save(request: Request, incident_id: int, version: int = Form(0), submit_as: str = Form("draft"),
         summary: str = Form(""), impact: str = Form(""), root_cause: str = Form(""),
         went_well: str = Form(""), went_badly: str = Form(""),
         person=Depends(responder_dep), svc: AccessService = Depends(get_service)):
    raw = {"summary": summary, "impact": impact, "root_cause": root_cause,
           "went_well": went_well, "went_badly": went_badly}
    complete = submit_as == "complete"
    try:
        changed = _svc(svc).save_review(person, incident_id, raw, version, complete=complete)
    except NotFound as e:
        return ui.error_html(404, str(e))
    except Conflict as e:
        return ui.error_html(409, f"{e}. Your text is below: copy it, reload the review page and add it again.",
                             draft=_draft(request))
    except NotWritable as e:
        return ui.error_html(409, str(e), draft=_draft(request))
    except ReviewError as e:      # too long, blank, or missing for completion: show the form again with the text
        incident = incidents.get(svc.conn, incident_id)
        return _page(request, svc, incident, 400, str(e), typed=domain_typed(raw), version=version)
    if not changed:
        return _go(incident_id, "review-same")
    return _go(incident_id, "review-completed" if complete else "review-saved")


def domain_typed(raw: dict) -> dict:
    """The text exactly as typed (line breaks normalised), for the form shown again after an error."""
    return {k: (raw.get(k) or "").replace("\r\n", "\n").replace("\r", "\n") for k in domain.FIELDS}


@router.post("/incidents/{incident_id}/review/reopen", dependencies=[Depends(csrf_dep)])
def reopen(request: Request, incident_id: int, version: int = Form(0),
           person=Depends(responder_dep), svc: AccessService = Depends(get_service)):
    try:
        changed = _svc(svc).reopen_review(person, incident_id, version)
    except NotFound as e:
        return ui.error_html(404, str(e))
    except Conflict as e:
        return ui.error_html(409, f"{e}. Reload the review page to see the latest.")
    except ReviewError as e:
        return ui.error_html(409, str(e))
    return _go(incident_id, "review-reopened" if changed else "review-reopen-same")


@router.get("/incidents/{incident_id}/export.txt")
def export(incident_id: int, download: int = 0, svc: AccessService = Depends(get_service)):
    try:
        text = _svc(svc).export_text(incident_id)
    except NotFound as e:
        return ui.error_html(404, str(e))
    headers = dict(ui.NO_STORE)
    if download:
        headers["Content-Disposition"] = f'attachment; filename="incident-{incident_id}.txt"'
    return Response(text, media_type="text/plain; charset=utf-8", headers=headers)
