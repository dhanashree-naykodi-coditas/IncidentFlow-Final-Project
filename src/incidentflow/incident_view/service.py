"""MOD-04 read models. Reads only, through the other modules' read functions; one read transaction per page."""
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Callable

from ..actions import domain as action_domain
from ..actions import service as actions
from ..db import utcnow
from ..incidents import repository as incidents
from ..timeline import service as timeline
from . import domain
from .domain import NotFound

TIMELINE_SHOWN = 20          # OQ-29, D-031


@dataclass
class OwnerLoad:
    name: str
    open_count: int
    overdue_count: int


@dataclass
class Overview:
    incident: object
    as_of: str
    last_update_at: str | None
    last_update_words: str
    latest_update: object | None          # the latest `update` entry, or None
    declared_words: str
    people: list = field(default_factory=list)
    unowned_open: int = 0
    open_actions: list = field(default_factory=list)      # (action, overdue) pairs, MOD-02 order
    done_count: int = 0
    entries: list = field(default_factory=list)          # newest first, at most TIMELINE_SHOWN
    total_entries: int = 0


@dataclass
class BoardRow:
    incident: object
    last_update_at: str | None
    last_update_words: str
    open_count: int
    overdue_count: int


@contextmanager
def _one_read(conn):
    """All reads of a page see the same state (IV-F08). Joins a transaction that is already open."""
    if conn.in_transaction:
        yield
        return
    conn.execute("BEGIN")
    try:
        yield
    finally:
        conn.rollback()


def _stamp(now) -> str:
    return now.strftime("%Y-%m-%dT%H:%M:%S")


def overview(conn, incident_id: int, now: Callable = utcnow) -> Overview:
    moment = now()
    today = moment.date()
    with _one_read(conn):
        incident = incidents.get(conn, incident_id)
        if incident is None:
            raise NotFound("incident not found")
        everything = actions.list_for_incident(conn, incident_id)
        entries = timeline.list_entries(conn, incident_id)
        last = timeline.last_updated(conn, incident_id)
    open_actions = [(a, action_domain.is_overdue(a.status, a.due_date, today))
                    for a in everything if a.status == "open"]
    loads: dict = {}
    unowned = 0
    for a, overdue in open_actions:
        if a.owner_person_id is None:
            unowned += 1
            continue
        load = loads.setdefault(a.owner_person_id, OwnerLoad(a.owner_name, 0, 0))
        load.open_count += 1
        load.overdue_count += 1 if overdue else 0
    updates = [e for e in entries if e.event_type == "update"]
    return Overview(
        incident=incident, as_of=_stamp(moment), last_update_at=last,
        last_update_words=domain.elapsed_words(last, moment),
        latest_update=updates[-1] if updates else None,
        declared_words=domain.elapsed_words(incident.declared_at, moment),
        people=sorted(loads.values(), key=lambda p: (-p.open_count, p.name)),
        unowned_open=unowned, open_actions=open_actions,
        done_count=len(everything) - len(open_actions),
        entries=list(reversed(entries))[:TIMELINE_SHOWN], total_entries=len(entries))


def board(conn, now: Callable = utcnow) -> list[BoardRow]:
    moment = now()
    today = moment.date()
    rows = []
    with _one_read(conn):
        for incident in incidents.list_all(conn):
            last = timeline.last_updated(conn, incident.id)
            open_ones = actions.open_for_incident(conn, incident.id)
            rows.append(BoardRow(
                incident=incident, last_update_at=last,
                last_update_words=domain.elapsed_words(last, moment), open_count=len(open_ones),
                overdue_count=sum(action_domain.is_overdue(a.status, a.due_date, today) for a in open_ones)))
    return sorted(rows, key=lambda r: (r.incident.status == "closed", -r.incident.id))
