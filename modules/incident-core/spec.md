# incident-core: Specification
Owner of: observable behaviour of MOD-01. Status: Approved (Gate B, 2026-12-22). Lifecycle points formerly marked OQ-16 were accepted by the user 2026-12-22 (D-020).

## Incident fields
title (required, non-empty, trimmed), severity (Sev1/Sev2/Sev3), status, affected service (free text, optional at declaration), impact (free text, optional at declaration), lead (a person or none), declared_by, declared_at (UTC). Data types and storage: `design.md`.

## Operations
| Operation | Who | Rules | Timeline event (via MOD-03) |
|---|---|---|---|
| declare | responder | title and severity required; declarer and time set by the system; initial status investigating | declared |
| change_severity | responder | value must be Sev1-Sev3; no-op if unchanged | severity_changed (old, new) |
| edit_details | responder | affected service and impact may be set or changed | details_changed |
| change_status | responder | transitions below | status_changed (old, new) |
| claim_lead | responder | succeeds only if no lead; otherwise shows the current lead (EC-001) | lead_changed |
| reassign_lead | responder | any responder may set another responder as lead, or clear it | lead_changed |
| view | any org member | read-only | none |

## Status transitions
| From | To | Notes |
|---|---|---|
| investigating | mitigating, resolved | |
| mitigating | investigating, resolved | Moving back is allowed (D-020) |
| resolved | investigating, mitigating (reopen), closed | Reopen keeps earlier timeline entries (EC-004), event type reopened |
| closed | none | Terminal in this baseline |

Closing is allowed with open actions and with no review (BR-004, EC-006, EC-008). It leaves actions untouched.

A closed incident is a finished record: severity, details and lead can no longer be changed either (D-027; code review IC-CR-01). Timeline entries for follow-up actions (MOD-02) are not affected.

## Errors
| Case | Behaviour |
|---|---|
| Missing/blank title, invalid severity | Rejected with a message naming the field; nothing saved |
| Invalid status transition | Rejected, current status shown |
| Change to a closed incident (severity, details, lead) | Rejected: "this incident is closed and can no longer be changed"; nothing saved |
| Non-responder tries to change | Rejected, nothing saved |
| Lead already claimed | Rejected, shows current lead and a hint to request reassignment |
| Timeline write fails | Whole operation rolled back (DEC-011: same transaction) |

## Concurrency
Two simultaneous claims: the first committed wins (EC-001). Two simultaneous status/severity changes: both applied in commit order; each event records the values it replaced.
