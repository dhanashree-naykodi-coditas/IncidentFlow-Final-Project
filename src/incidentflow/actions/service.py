"""MOD-02 operations (modules/actions/spec.md). Each change and its timeline event are one transaction.

Actions never look at the incident's status (REQ-007): the only incident check is that it exists.
Read functions at the bottom are for MOD-04 and MOD-05.
"""
import sqlite3
from typing import Callable

from ..access import repository as people
from ..access.repository import Person
from ..access.service import NotAllowed
from ..db import iso, transaction, utcnow
from ..incidents import repository as incidents
from ..timeline import service as timeline
from . import domain, repository as repo
from .domain import NotFound, OwnerTaken, ValidationError
from .repository import Action


class ActionService:
    def __init__(self, conn: sqlite3.Connection, now: Callable = utcnow):
        self.conn = conn
        self.now = now

    # -- helpers ------------------------------------------------------------
    @staticmethod
    def _require_responder(actor: Person | None) -> Person:
        if actor is None or not actor.is_responder or not actor.active:
            raise NotAllowed("only responders can make changes")
        return actor

    def _get(self, action_id: int) -> Action:
        a = repo.get(self.conn, action_id)
        if a is None:
            raise NotFound("action not found")
        return a

    def _record(self, incident_id, event_type, actor, payload):
        timeline.record(self.conn, incident_id, event_type, actor.id, payload, now=self.now)

    def _owner(self, owner_id: int) -> Person:
        p = people.get_person(self.conn, owner_id)
        if p is None or not p.active or not p.is_responder:
            raise ValidationError("the owner must be an active responder")
        return p

    # -- operations -----------------------------------------------------------
    def create_action(self, actor, incident_id, title, due_date=None, owner_me: bool = True) -> int:
        self._require_responder(actor)
        title = domain.clean_title(title)
        due = domain.parse_due(due_date)
        owner = actor if owner_me else None
        with transaction(self.conn):
            if not incidents.exists(self.conn, incident_id):
                raise NotFound("incident not found")
            aid = repo.insert(self.conn, incident_id, title, owner.id if owner else None, due, actor.id,
                              iso(self.now()))
            self._record(incident_id, "action_created", actor,
                         {"action_id": aid, "title": title, "owner": owner.name if owner else None,
                          "owner_id": owner.id if owner else None, "due_date": due})
        return aid

    def claim_action(self, actor, action_id) -> bool:
        self._require_responder(actor)
        with transaction(self.conn):
            a = self._get(action_id)
            if not repo.claim_if_free(self.conn, action_id, actor.id, iso(self.now())):
                raise OwnerTaken(self._get(action_id).owner_name)
            self._record(a.incident_id, "action_owner_changed", actor,
                         {"action_id": a.id, "title": a.title, "old": None, "new": actor.name,
                          "old_id": None, "new_id": actor.id})
        return True

    def reassign_action(self, actor, action_id, new_owner_id: int | None) -> bool:
        self._require_responder(actor)
        new = self._owner(new_owner_id) if new_owner_id is not None else None
        with transaction(self.conn):
            a = self._get(action_id)
            if a.owner_person_id == (new.id if new else None):
                return False
            repo.update(self.conn, action_id, owner_person_id=new.id if new else None, updated_at=iso(self.now()))
            self._record(a.incident_id, "action_owner_changed", actor,
                         {"action_id": a.id, "title": a.title, "old": a.owner_name,
                          "new": new.name if new else None, "old_id": a.owner_person_id,
                          "new_id": new.id if new else None})
        return True

    def set_status(self, actor, action_id, new_status) -> bool:
        self._require_responder(actor)
        new_status = domain.check_status(new_status)
        with transaction(self.conn):
            a = self._get(action_id)
            if a.status == new_status:
                return False
            repo.update(self.conn, action_id, status=new_status, updated_at=iso(self.now()))
            self._record(a.incident_id, "action_status_changed", actor,
                         {"action_id": a.id, "title": a.title, "old": a.status, "new": new_status})
        return True

    def edit_action(self, actor, action_id, title, due_date) -> bool:
        self._require_responder(actor)
        title = domain.clean_title(title)
        due = domain.parse_due(due_date)
        with transaction(self.conn):
            a = self._get(action_id)
            changes = {}
            if title != a.title:
                changes["title"] = {"old": a.title, "new": title}
            if due != a.due_date:
                changes["due_date"] = {"old": a.due_date, "new": due}
            if not changes:
                return False
            repo.update(self.conn, action_id, title=title, due_date=due, updated_at=iso(self.now()))
            self._record(a.incident_id, "action_details_changed", actor,
                         {"action_id": a.id, "title": title, "changes": changes})
        return True

    # -- reads (anyone, D-024) ------------------------------------------------
    def get(self, action_id: int) -> Action:
        return self._get(action_id)

    def list_for_incident(self, incident_id: int) -> list[Action]:
        return repo.list_for_incident(self.conn, incident_id)


def get_action(conn, action_id) -> Action | None:
    return repo.get(conn, action_id)


def list_for_incident(conn, incident_id) -> list[Action]:
    return repo.list_for_incident(conn, incident_id)


def open_for_incident(conn, incident_id) -> list[Action]:
    return repo.open_for_incident(conn, incident_id)
