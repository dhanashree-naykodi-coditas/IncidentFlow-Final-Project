"""Rules and the plain-text export layout from modules/review/spec.md. No I/O."""
import re

FIELDS = ("summary", "impact", "root_cause", "went_well", "went_badly")
LABELS = {"summary": "Summary", "impact": "Impact", "root_cause": "Root cause",
          "went_well": "What went well", "went_badly": "What went badly"}
GUIDES = {
    "summary": "What happened and how it was resolved, in a few sentences.",
    "impact": "Who or what was affected, and for how long.",
    "root_cause": "Why it happened: the causes in the system or the process, not who was involved.",
    "went_well": "What helped: things to keep doing.",
    "went_badly": "What got in the way: things to change.",
}
MAX_FIELD = 5000                              # A-11
# Control characters (other than line break and tab), the line and paragraph separators and the bidirectional
# override characters. They can clear or recolour a terminal or reverse text when a file is printed or pasted
# (RV-CR-01): refused in the review fields, shown as "?" in the export.
_CONTROL = re.compile("[\x00-\x08\x0b-\x1f\x7f-\x9f\u2028\u2029\u202a-\u202e\u2066-\u2069]")
REQUIRED_TO_COMPLETE = ("summary", "root_cause")
WRITABLE_STATUSES = ("resolved", "closed")    # OQ-31, D-033


class ReviewError(Exception):
    """Base class for rejected review operations; nothing is saved."""


class ValidationError(ReviewError):
    pass


class NotFound(ReviewError):
    pass


class NotWritable(ReviewError):
    pass


class Conflict(ReviewError):
    def __init__(self, saved_by, saved_at):
        super().__init__(f"{saved_by} saved this review first, at {saved_at} UTC")
        self.saved_by, self.saved_at = saved_by, saved_at


def can_write(incident_status: str) -> bool:
    return incident_status in WRITABLE_STATUSES


def clean_fields(raw: dict) -> dict:
    """Line breaks normalised (browsers send CRLF) and outer whitespace trimmed; length checked per field."""
    out = {}
    for key in FIELDS:
        text = (raw.get(key) or "").replace("\r\n", "\n").replace("\r", "\n").strip()
        if len(text) > MAX_FIELD:
            raise ValidationError(f"{LABELS[key].lower()} is too long: at most {MAX_FIELD} characters")
        if _CONTROL.search(text):
            raise ValidationError(f"{LABELS[key].lower()} contains control characters, which cannot be saved")
        out[key] = text
    return out


def missing_for_completion(fields: dict) -> list[str]:
    return [LABELS[k].lower() for k in REQUIRED_TO_COMPLETE if not fields.get(k)]


def state_of(review) -> str:
    if review is None:
        return "not started"
    return "complete" if review.status == "complete" else "in progress"


def state_words(state: str) -> str:
    """Shown on pages: 'not done' is what EC-008 asks for."""
    return state if state == "complete" else f"not done ({state})"


# -- plain-text export --------------------------------------------------------------------------
def plain(text) -> str:
    """Text for the export: control and bidirectional-override characters become a visible "?" (RV-CR-01)."""
    return _CONTROL.sub("?", str(text if text is not None else ""))


def oneline(text) -> str:
    """Free text on a single line: line breaks and runs of spaces become one space."""
    return re.sub(r"\s+", " ", plain(text)).strip()


def indent(text) -> str:
    """Free text on lines of its own, every line indented, so no line can look like a heading."""
    lines = plain(text).replace("\r\n", "\n").replace("\r", "\n").split("\n")
    return "\n".join(("    " + ln) if ln.strip() else "" for ln in lines)


def export_text(incident, entries, describe, review, actions, exported_at: str, overdue) -> str:
    out = [f"INCIDENT {incident.id}: {oneline(incident.title)}",
           f"Exported {exported_at} UTC. A snapshot: later changes are not included.", "",
           "SUMMARY",
           f"Status: {incident.status}", f"Severity: {incident.severity}",
           f"Lead: {oneline(incident.lead_name) or 'nobody'}",
           f"Affected service: {oneline(incident.affected_service) or 'not recorded'}",
           f"Impact: {oneline(incident.impact) or 'not recorded'}",
           f"Declared by: {oneline(incident.declared_by_name)} at {incident.declared_at} UTC", "",
           "TIMELINE (oldest first; times UTC)"]
    for e in entries:
        out += [f"{e.occurred_at}  {oneline(e.actor_name)}  {e.event_type}", indent(describe(e))]
    if not entries:
        out.append("(no entries)")
    out += ["", f"REVIEW ({state_of(review)})"]
    if review is None:
        out.append("No review has been written yet.")
    else:
        for key in FIELDS:
            out += [f"{LABELS[key]}:", indent(getattr(review, key)) if getattr(review, key) else "    (empty)"]
        out.append(f"Last saved by {oneline(review.updated_by_name)} at {review.updated_at} UTC.")
        if review.status == "complete":
            out.append(f"Completed by {oneline(review.completed_by_name)} at {review.completed_at} UTC.")
    out += ["", "ACTIONS (open ones are follow-ups still to do)"]
    for a in actions:
        due = f"due {a.due_date}" if a.due_date else "no due date"
        late = " (overdue)" if overdue(a) else ""
        out += [f"[{a.status}] {oneline(a.title)}",
                f"    owner {oneline(a.owner_name) or 'nobody yet'}, {due}{late}"]
    if not actions:
        out.append("(no actions)")
    return "\n".join(out) + "\n"
