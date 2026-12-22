"""Validation and the overdue rule from modules/actions/spec.md. No I/O."""
import re
from datetime import date

STATUSES = ("open", "done")
MAX_TITLE = 200   # A-10


class ActionError(Exception):
    """Base class for rejected action operations; nothing is saved."""


class ValidationError(ActionError):
    pass


class NotFound(ActionError):
    pass


class OwnerTaken(ActionError):
    def __init__(self, owner_name):
        super().__init__(f"{owner_name} already owns this action; ask them or another responder to reassign it")
        self.owner_name = owner_name


def clean_title(title) -> str:
    title = (title or "").strip()
    if not title:
        raise ValidationError("title is required")
    if len(title) > MAX_TITLE:
        raise ValidationError(f"title must be at most {MAX_TITLE} characters")
    return title


def parse_due(value) -> str | None:
    """A real calendar date written YYYY-MM-DD, or None when empty."""
    value = (value or "").strip()
    if not value:
        return None
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValidationError("due date must be a real date written YYYY-MM-DD")
    try:
        date.fromisoformat(value)
    except ValueError:
        raise ValidationError("due date must be a real date written YYYY-MM-DD") from None
    return value


def check_status(status) -> str:
    if status not in STATUSES:
        raise ValidationError("status must be open or done")
    return status


def is_overdue(status: str, due_date: str | None, today: date) -> bool:
    """Open, has a due date, and the date is before today's UTC date. Done is never overdue."""
    return status == "open" and due_date is not None and date.fromisoformat(due_date) < today
