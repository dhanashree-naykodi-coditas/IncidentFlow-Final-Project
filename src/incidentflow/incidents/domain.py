"""Validation and status transitions from modules/incident-core/spec.md. No I/O."""

SEVERITIES = ("Sev1", "Sev2", "Sev3")
STATUSES = ("investigating", "mitigating", "resolved", "closed")
TRANSITIONS = {
    "investigating": ("mitigating", "resolved"),
    "mitigating": ("investigating", "resolved"),
    "resolved": ("investigating", "mitigating", "closed"),   # first two are a reopen (EC-004)
    "closed": (),                                            # terminal (D-020)
}
MAX_TITLE = 200
MAX_TEXT = 2000


class IncidentError(Exception):
    """Base class for rejected incident operations; nothing is saved."""


class ValidationError(IncidentError):
    pass


class TransitionError(IncidentError):
    def __init__(self, current, wanted):
        super().__init__(f"cannot change status from {current} to {wanted}")
        self.current = current


class NotFound(IncidentError):
    pass


class IncidentClosed(IncidentError):
    def __init__(self):
        super().__init__("this incident is closed and can no longer be changed")


class LeadTaken(IncidentError):
    def __init__(self, lead_name):
        super().__init__(f"{lead_name} is already lead; ask them or another responder to reassign")
        self.lead_name = lead_name


def clean_title(title) -> str:
    title = (title or "").strip()
    if not title:
        raise ValidationError("title is required")
    if len(title) > MAX_TITLE:
        raise ValidationError(f"title must be at most {MAX_TITLE} characters")
    return title


def check_severity(severity) -> str:
    if severity not in SEVERITIES:
        raise ValidationError("severity must be Sev1, Sev2 or Sev3")
    return severity


def clean_text(value, label) -> str:
    value = (value or "").strip()
    if len(value) > MAX_TEXT:
        raise ValidationError(f"{label} must be at most {MAX_TEXT} characters")
    return value


def is_reopen(old: str, new: str) -> bool:
    return old == "resolved" and new in ("investigating", "mitigating")


def next_statuses(status: str) -> tuple:
    return TRANSITIONS[status]
