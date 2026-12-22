"""MOD-05 operations (modules/review/spec.md). Each change and its timeline event are one transaction.

Reads at the bottom are used by the pages and the export; the export is built inside one read transaction.
"""
import sqlite3
from typing import Callable

from ..access.repository import Person
from ..access.service import NotAllowed
from ..actions import domain as action_domain
from ..actions import service as actions
from ..db import iso, read_snapshot, transaction, utcnow
from ..incidents import repository as incidents
from ..timeline import service as timeline
from . import domain, repository as repo
from .domain import Conflict, NotFound, NotWritable, ValidationError
from .repository import Review


class ReviewService:
    def __init__(self, conn: sqlite3.Connection, now: Callable = utcnow):
        self.conn = conn
        self.now = now

    @staticmethod
    def _require_responder(actor: Person | None) -> Person:
        if actor is None or not actor.is_responder or not actor.active:
            raise NotAllowed("only responders can make changes")
        return actor

    def _incident(self, incident_id: int):
        incident = incidents.get(self.conn, incident_id)
        if incident is None:
            raise NotFound("incident not found")
        return incident

    def _require_writable(self, incident):
        if not domain.can_write(incident.status):
            raise NotWritable("a review can be written once the incident is resolved or closed")

    # -- operations -------------------------------------------------------------------------
    def save_review(self, actor, incident_id: int, raw_fields: dict, expected_version: int = 0,
                    complete: bool = False) -> bool:
        """Save the five fields. `expected_version` is 0 for a first save, otherwise the version the form was
        loaded with. Returns False when nothing changed. With `complete`, also marks the review complete."""
        self._require_responder(actor)
        fields = domain.clean_fields(raw_fields)
        if complete:
            missing = domain.missing_for_completion(fields)
            if missing:
                raise ValidationError("to mark the review complete, fill in " + " and ".join(missing))
        with transaction(self.conn):
            incident = self._incident(incident_id)
            self._require_writable(incident)
            current = repo.get(self.conn, incident_id)
            at = iso(self.now())
            if current is None:
                if expected_version != 0:
                    raise NotFound("review not found")
                if not any(fields.values()):
                    raise ValidationError("nothing to save: fill in at least one field")
                repo.insert(self.conn, incident_id, fields, "complete" if complete else "draft", actor.id, at)
                if complete:
                    self._record(incident_id, actor, "review_completed", {"version": 1})
                return True
            if expected_version != current.version:
                raise Conflict(current.updated_by_name, current.updated_at)
            if current.status == "complete":
                if complete and fields == current.fields():
                    return False
                raise NotWritable("the review is complete: reopen it before changing it")
            if fields == current.fields() and not complete:
                return False
            status = "complete" if complete else "draft"
            if not repo.update_if_version(self.conn, incident_id, current.version, fields, status, actor.id, at):
                latest = repo.get(self.conn, incident_id)
                raise Conflict(latest.updated_by_name, latest.updated_at)
            if complete:
                self._record(incident_id, actor, "review_completed", {"version": current.version + 1})
            return True

    def reopen_review(self, actor, incident_id: int, expected_version: int | None = None) -> bool:
        """Complete becomes in progress. False when it was not complete (nothing recorded)."""
        self._require_responder(actor)
        with transaction(self.conn):
            incident = self._incident(incident_id)
            self._require_writable(incident)
            current = repo.get(self.conn, incident_id)
            if current is None:
                raise NotFound("there is no review to reopen")
            if expected_version is not None and expected_version != current.version:
                raise Conflict(current.updated_by_name, current.updated_at)
            if current.status != "complete":
                return False
            if not repo.reopen_if_version(self.conn, incident_id, current.version, actor.id, iso(self.now())):
                latest = repo.get(self.conn, incident_id)
                raise Conflict(latest.updated_by_name, latest.updated_at)
            self._record(incident_id, actor, "review_reopened", {"version": current.version + 1})
            return True

    def _record(self, incident_id, actor, event_type, payload):
        timeline.record(self.conn, incident_id, event_type, actor.id, payload, now=self.now)

    # -- reads ---------------------------------------------------------------------------------
    def export_text(self, incident_id: int) -> str:
        moment = self.now()
        today = moment.date()
        with read_snapshot(self.conn):
            incident = self._incident(incident_id)
            entries = timeline.list_entries(self.conn, incident_id)
            review = repo.get(self.conn, incident_id)
            acts = actions.list_for_incident(self.conn, incident_id)
        return domain.export_text(
            incident, entries, timeline.describe, review, acts, moment.strftime("%Y-%m-%d %H:%M"),
            lambda a: action_domain.is_overdue(a.status, a.due_date, today))


def get_review(conn, incident_id: int) -> Review | None:
    return repo.get(conn, incident_id)


def state_of(conn, incident_id: int) -> str:
    return domain.state_of(repo.get(conn, incident_id))
