"""MOD-01 operations (modules/incident-core/spec.md). Each change and its timeline event are one transaction."""
import sqlite3
from typing import Callable

from ..access import repository as people
from ..access.repository import Person
from ..access.service import NotAllowed
from ..db import iso, transaction, utcnow
from ..timeline import service as timeline
from . import domain, repository as repo
from .domain import IncidentClosed, LeadTaken, NotFound, TransitionError, ValidationError
from .repository import Incident


class IncidentService:
    def __init__(self, conn: sqlite3.Connection, now: Callable = utcnow):
        self.conn = conn
        self.now = now

    # -- helpers ------------------------------------------------------------
    @staticmethod
    def _require_responder(actor: Person | None) -> Person:
        if actor is None or not actor.is_responder or not actor.active:
            raise NotAllowed("only responders can make changes")
        return actor

    def _get(self, incident_id: int) -> Incident:
        inc = repo.get(self.conn, incident_id)
        if inc is None:
            raise NotFound("incident not found")
        return inc

    def _get_open(self, incident_id: int) -> Incident:
        """Like _get, but a closed incident cannot be changed (D-027)."""
        inc = self._get(incident_id)
        if inc.status == "closed":
            raise IncidentClosed()
        return inc

    def _record(self, incident_id, event_type, actor, payload):
        timeline.record(self.conn, incident_id, event_type, actor.id, payload, now=self.now)

    # -- reads (anyone, D-024) ------------------------------------------------
    def get(self, incident_id: int) -> Incident:
        return self._get(incident_id)

    def list_all(self) -> list[Incident]:
        return repo.list_all(self.conn)

    # -- operations -----------------------------------------------------------
    def declare(self, actor, title, severity, affected_service="", impact="") -> int:
        self._require_responder(actor)
        title = domain.clean_title(title)
        severity = domain.check_severity(severity)
        affected_service = domain.clean_text(affected_service, "affected service")
        impact = domain.clean_text(impact, "impact")
        with transaction(self.conn):
            iid = repo.insert(self.conn, title, severity, affected_service, impact, actor.id, iso(self.now()))
            self._record(iid, "declared", actor, {"title": title, "severity": severity})
        return iid

    def change_severity(self, actor, incident_id, new_severity) -> bool:
        self._require_responder(actor)
        new_severity = domain.check_severity(new_severity)
        with transaction(self.conn):
            inc = self._get_open(incident_id)
            if inc.severity == new_severity:
                return False
            repo.update(self.conn, incident_id, severity=new_severity, updated_at=iso(self.now()))
            self._record(incident_id, "severity_changed", actor, {"old": inc.severity, "new": new_severity})
        return True

    def edit_details(self, actor, incident_id, affected_service, impact) -> bool:
        self._require_responder(actor)
        affected_service = domain.clean_text(affected_service, "affected service")
        impact = domain.clean_text(impact, "impact")
        with transaction(self.conn):
            inc = self._get_open(incident_id)
            payload = {}
            if affected_service != inc.affected_service:
                payload["affected_service"] = {"old": inc.affected_service, "new": affected_service}
            if impact != inc.impact:
                payload["impact"] = {"old": inc.impact, "new": impact}
            if not payload:
                return False
            repo.update(self.conn, incident_id, affected_service=affected_service, impact=impact,
                        updated_at=iso(self.now()))
            self._record(incident_id, "details_changed", actor, payload)
        return True

    def change_status(self, actor, incident_id, new_status) -> bool:
        self._require_responder(actor)
        if new_status not in domain.STATUSES:
            raise ValidationError("status must be investigating, mitigating, resolved or closed")
        with transaction(self.conn):
            inc = self._get(incident_id)
            if new_status not in domain.next_statuses(inc.status):
                raise TransitionError(inc.status, new_status)
            kind = "reopened" if domain.is_reopen(inc.status, new_status) else "status_changed"
            repo.update(self.conn, incident_id, status=new_status, updated_at=iso(self.now()))
            self._record(incident_id, kind, actor, {"old": inc.status, "new": new_status})
        return True

    def claim_lead(self, actor, incident_id) -> bool:
        self._require_responder(actor)
        with transaction(self.conn):
            self._get_open(incident_id)
            if not repo.claim_lead_if_free(self.conn, incident_id, actor.id, iso(self.now())):
                raise LeadTaken(self._get(incident_id).lead_name)
            self._record(incident_id, "lead_changed", actor,
                         {"old": None, "new": actor.name, "old_id": None, "new_id": actor.id})
        return True

    def reassign_lead(self, actor, incident_id, new_lead_id: int | None) -> bool:
        self._require_responder(actor)
        new = None
        if new_lead_id is not None:
            new = people.get_person(self.conn, new_lead_id)
            if new is None or not new.active or not new.is_responder:
                raise ValidationError("the lead must be an active responder")
        with transaction(self.conn):
            inc = self._get_open(incident_id)
            if inc.lead_person_id == (new.id if new else None):
                return False
            repo.update(self.conn, incident_id, lead_person_id=new.id if new else None,
                        updated_at=iso(self.now()))
            self._record(incident_id, "lead_changed", actor,
                         {"old": inc.lead_name, "new": new.name if new else None,
                          "old_id": inc.lead_person_id, "new_id": new.id if new else None})
        return True
