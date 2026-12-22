"""MOD-04 pages. Read only: no write route, no form (IV-S03). Reading needs no sign-in (D-024)."""
from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse

from .. import ui
from ..access.service import AccessService
from ..access.web import get_service
from ..review import domain as review_domain
from ..timeline import service as timeline
from . import domain, service
from .domain import NotFound

router = APIRouter()

OVERVIEW = ui.template("incident_overview.html", """
{% block title %}Incident {{ i.id }}{% endblock %}{% block body %}
<h1>Incident {{ i.id }}: {{ i.title }}</h1>
<p class="note">Shown as of {{ o.as_of }} UTC. Reload the page to see changes.</p>
<p><a href="/incidents">All incidents</a></p>
<h2>Summary</h2>
<table><caption>Summary of the incident</caption>
<tr><th scope="row">Status</th><td>{{ i.status }}</td></tr>
<tr><th scope="row">Severity</th><td>{{ i.severity }}</td></tr>
<tr><th scope="row">Lead</th><td>{{ i.lead_name or "nobody" }}</td></tr>
<tr><th scope="row">Affected service</th><td>{{ i.affected_service or "not recorded" }}</td></tr>
<tr><th scope="row">Impact</th><td>{{ i.impact or "not recorded" }}</td></tr>
<tr><th scope="row">Declared by</th><td>{{ i.declared_by_name }} at {{ i.declared_at }} UTC</td></tr>
<tr><th scope="row">Review</th><td>{{ review_text }} (<a href="/incidents/{{ i.id }}/review">open the review</a>)</td></tr></table>
<h2>Last status update</h2>
{% if o.latest_update %}<p>{{ o.last_update_at }} UTC ({{ o.last_update_words }}), by {{ o.latest_update.actor_name }}:</p>
<blockquote>{{ o.latest_update.payload.get("text", "") }}</blockquote>
{% else %}<p>No status update yet. Declared {{ i.declared_at }} UTC ({{ o.declared_words }}).</p>{% endif %}
<h2>Who is doing what</h2>
<ul><li>Lead: {{ i.lead_name or "nobody" }}</li>
{% for p in o.people %}<li>{{ p.name }}: {{ count(p.open_count, "open action") }}{% if p.overdue_count %}, {{ p.overdue_count }} overdue{% endif %}</li>
{% endfor %}{% if o.unowned_open %}<li>Nobody yet: {{ count(o.unowned_open, "open action") }} with no owner</li>{% endif %}</ul>
{% if not o.open_actions %}<p>No open actions.</p>{% endif %}
<h2>{% if i.status == "closed" %}Follow-ups still open{% else %}Open actions{% endif %}</h2>
{% if o.open_actions %}<table><caption>{% if i.status == "closed" %}Follow-ups still open{% else %}Open actions{% endif %}</caption>
<tr><th scope="col">Action</th><th scope="col">Owner</th><th scope="col">Due</th></tr>
{% for a, overdue in o.open_actions %}<tr><td><a href="/actions/{{ a.id }}">{{ a.title }}</a></td><td>{{ a.owner_name or "nobody yet" }}</td>
<td>{% if a.due_date %}{{ a.due_date }}{% if overdue %} (Overdue){% endif %}{% else %}none{% endif %}</td></tr>{% endfor %}</table>
{% else %}<p>Nothing is open.</p>{% endif %}
<p>{{ o.done_count }} done. <a href="/incidents/{{ i.id }}/actions">All actions</a></p>
<h2>Timeline</h2>
{% if o.entries %}{% if o.total_entries > o.entries|length %}<p>Showing the latest {{ o.entries|length }} of {{ o.total_entries }}.</p>{% endif %}
<table><caption>Latest entries, newest first; times are UTC</caption>
<tr><th scope="col">Time (UTC)</th><th scope="col">Type</th><th scope="col">By</th><th scope="col">What happened</th></tr>
{% for e in o.entries %}<tr><td>{{ e.occurred_at }}</td><td>{{ e.event_type }}</td><td>{{ e.actor_name }}</td><td>{{ describe(e) }}</td></tr>{% endfor %}</table>
{% else %}<p>No entries.</p>{% endif %}
<h2>More</h2>
<ul><li><a href="/incidents/{{ i.id }}/timeline">Full timeline</a></li><li><a href="/incidents/{{ i.id }}/actions">All actions</a></li>
<li><a href="/incidents/{{ i.id }}/review">Review</a></li><li><a href="/incidents/{{ i.id }}/export.txt">Export as text</a></li>
{% if person and person.is_responder %}<li><a href="/incidents/{{ i.id }}/manage">Change this incident</a></li>
<li><a href="/incidents/{{ i.id }}/timeline#text">Post an update</a></li>
<li><a href="/incidents/{{ i.id }}/actions">Add or change actions</a></li>{% endif %}</ul>
{% if not (person and person.is_responder) %}<p class="note">Sign in as a responder to change anything.</p>{% endif %}{% endblock %}""")

BOARD = ui.template("incident_list.html", """
{% block title %}Incidents{% endblock %}{% block body %}
<h1>Incidents</h1>
{% if person and person.is_responder %}<p><a href="/incidents/new">Declare an incident</a></p>
{% else %}<p class="note">Anyone can read incidents. Sign in as a responder to declare or change them.</p>{% endif %}
{% if rows %}<table><caption>All incidents, not closed first; times are UTC</caption>
<tr><th scope="col">ID</th><th scope="col">Title</th><th scope="col">Severity</th><th scope="col">Status</th>
<th scope="col">Lead</th><th scope="col">Last status update</th><th scope="col">Open actions</th></tr>
{% for r in rows %}<tr><td>{{ r.incident.id }}</td><td><a href="/incidents/{{ r.incident.id }}">{{ r.incident.title }}</a></td>
<td>{{ r.incident.severity }}</td><td>{{ r.incident.status }}</td><td>{{ r.incident.lead_name or "nobody" }}</td>
<td>{{ r.last_update_at }} UTC ({{ r.last_update_words }})</td>
<td>{{ r.open_count }}{% if r.overdue_count %} ({{ r.overdue_count }} overdue){% endif %}</td></tr>{% endfor %}
</table>{% else %}<p>No incidents yet.</p>{% endif %}{% endblock %}""")


@router.get("/")
def home():
    return RedirectResponse("/incidents", status_code=303)


@router.get("/incidents")
def list_page(request: Request, svc: AccessService = Depends(get_service)):
    return ui.render("incident_list.html", request, svc, rows=service.board(svc.conn))


@router.get("/incidents/{incident_id}")
def overview_page(request: Request, incident_id: int, svc: AccessService = Depends(get_service)):
    try:
        o = service.overview(svc.conn, incident_id)
    except NotFound as e:
        return ui.error_html(404, str(e))
    return ui.render("incident_overview.html", request, svc, o=o, i=o.incident,
                     describe=timeline.describe, count=domain.count_words,
                     review_text=review_domain.state_words(o.review_state))
