"""MOD-03 operations and the `record` contract (modules/timeline/spec.md, DEC-011).

`record` runs inside the caller's transaction and never commits. This module never calls
MOD-01 or MOD-02 services; it only reads the incident table through incidents.repository.
"""
from typing import Callable

from ..access.service import NotAllowed
from ..db import iso, transaction, utcnow
from ..incidents import repository as incidents
from . import repository as repo
from .repository import EVENT_TYPES, Entry

MAX_UPDATE = 2000  # OQ-17 / D-021


class RecordError(ValueError):
    """`record` rejected the entry; nothing was written."""


class UpdateRejected(ValueError):
    """An update could not be posted (blank, too long, closed incident, unknown incident)."""


class IncidentMissing(UpdateRejected):
    """The incident does not exist."""


def record(conn, incident_id: int, event_type: str, actor_id: int | None, payload: dict | None = None,
           now: Callable = utcnow) -> int:
    if event_type not in EVENT_TYPES:
        raise RecordError(f"unknown event type: {event_type}")
    if not incidents.exists(conn, incident_id):
        raise RecordError(f"unknown incident: {incident_id}")
    if actor_id is None or not repo.person_exists(conn, actor_id):
        raise RecordError("an entry needs a known actor")
    return repo.insert(conn, incident_id, event_type, actor_id, iso(now()), payload or {})


def post_update(conn, actor, incident_id: int, text: str, now: Callable = utcnow) -> int:
    if actor is None or not actor.is_responder:
        raise NotAllowed("only responders can post updates")
    text = (text or "").strip()
    if not text:
        raise UpdateRejected("update text is required")
    if len(text) > MAX_UPDATE:
        raise UpdateRejected(f"update text must be at most {MAX_UPDATE} characters")
    with transaction(conn):
        status = incidents.get_status(conn, incident_id)
        if status is None:
            raise IncidentMissing("incident not found")
        if status == "closed":
            raise UpdateRejected("this incident is closed; updates cannot be posted")
        return record(conn, incident_id, "update", actor.id, {"text": text}, now=now)


def list_entries(conn, incident_id: int) -> list[Entry]:
    return repo.list_for(conn, incident_id)


def last_updated(conn, incident_id: int) -> str | None:
    """Latest `update` entry time, else the declaration time (D-021)."""
    latest = repo.latest_update_time(conn, incident_id)
    if latest:
        return latest
    inc = incidents.get(conn, incident_id)
    return inc.declared_at if inc else None


SHOWN_LIMIT = 120


def _shown(value) -> str:
    """A stored value as it reads in the timeline: quoted, shortened, or 'nothing' when empty."""
    value = (value or "").strip()
    if not value:
        return "nothing"
    return '"' + (value if len(value) <= SHOWN_LIMIT else value[:SHOWN_LIMIT] + "...") + '"'


def describe(entry: Entry) -> str:
    """Plain-text description, never colour-only (XC-11). Callers must escape on output."""
    p, t = entry.payload, entry.event_type
    if t == "update":
        return p.get("text", "")
    if t == "declared":
        return f"Declared as {p.get('severity')}: {p.get('title')}"
    if t == "severity_changed":
        return f"Severity changed from {p.get('old')} to {p.get('new')}"
    if t == "status_changed":
        return f"Status changed from {p.get('old')} to {p.get('new')}"
    if t == "reopened":
        return f"Reopened: status changed from {p.get('old')} to {p.get('new')}"
    if t == "details_changed":
        parts = [f"{k.replace('_', ' ')} changed from {_shown(p[k].get('old'))} to {_shown(p[k].get('new'))}"
                 for k in ("affected_service", "impact") if k in p]
        return "Details updated: " + "; ".join(parts)
    if t == "lead_changed":
        return f"Lead changed from {p.get('old') or 'nobody'} to {p.get('new') or 'nobody'}"
    if t.startswith("action_"):
        return _describe_action(t, p)
    if t == "review_completed":
        return "Review marked complete"
    if t == "review_reopened":
        return "Review reopened for changes"
    return t.replace("_", " ").capitalize() + (f": {p}" if p else "")


def _who(name) -> str:
    return name or "nobody"


def _describe_action(t: str, p: dict) -> str:
    """Readable wording for MOD-02's events (TL-CR-05). Missing keys are tolerated."""
    label = f"Action {_shown(p.get('title'))}" if p.get("title") else "Action"
    if t == "action_created":
        extra = f", due {p['due_date']}" if p.get("due_date") else ""
        return f"{label} created, owner {_who(p.get('owner'))}{extra}"
    if t == "action_owner_changed":
        return f"{label}: owner changed from {_who(p.get('old'))} to {_who(p.get('new'))}"
    if t == "action_status_changed":
        return f"{label}: status changed from {p.get('old')} to {p.get('new')}"
    if t == "action_details_changed":
        ch = p.get("changes", {})
        parts = [f"{k.replace('_', ' ')} changed from {_shown(v.get('old'))} to {_shown(v.get('new'))}"
                 for k, v in ch.items()]
        return f"{label} edited: " + "; ".join(parts)
    return t.replace("_", " ").capitalize()
