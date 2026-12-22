# Architecture
Status: **Approved at G4 by the user, 2026-12-22**, with the stack chosen later in DEC-016 (OQ-13) and the closed state in D-019 (OQ-14). Options and reasons for each choice are in `DECISIONS.md` (DEC-009..DEC-016); this file holds only the resulting shape. The skill's external standards checklists do not exist here (DEC-001), so no checklist review is claimed.

## Shape (DEC-009..DEC-016)
One deployable web application (modular monolith) with a single relational database. Modules MOD-01..05 (`DEPENDENCIES.md`) are code-level modules in the same process, not separate services: scale is evaluation-size (A-09) and every extra component needs a reason.

| Concern | Proposed shape | Decision |
|---|---|---|
| Delivery | Browser-based web app, server-side logic, one process | DEC-009 |
| Data | Single relational store, one transaction per user action | DEC-010 |
| Timeline (OQ-12) | MOD-01/02/03 write events through an interface MOD-03 owns; same transaction; no read-back, so no cycle | DEC-011 |
| Access (BR-006) | Org members read without login rights to write; responders authenticate to write | DEC-012 |
| Integrations (OQ-05) | None in baseline; a seam only | DEC-013 |

## Data model (logical, technology-neutral)
| Entity | Owner module | Key fields | Notes |
|---|---|---|---|
| Person | cross-cutting (access) | id, name, is_responder | Declarer, owners, authors refer to it |
| Incident | MOD-01 | id, title, severity (Sev1-3), status, affected service, impact, lead (Person, optional), declared_by, declared_at | Status transitions below |
| Action | MOD-02 | id, incident_id, title, owner (exactly one, BR-003), status (open/done), due_date (optional) | Survives incident close (BR-004) |
| TimelineEvent | MOD-03 | id, incident_id, type, actor, occurred_at, text/old-new values | Append-only; types: declared, severity_changed, status_changed, update, action_*, lead_changed, reopened, resolved |
| Review | MOD-05 | incident_id (one per incident), summary, impact, root_cause, went_well, went_badly | Follow-ups are Actions, not copied text (one owner per fact) |

Relationships: Incident 1—n Action, Incident 1—n TimelineEvent, Incident 1—0..1 Review, Person 1—n of each "who" field.
Status transitions (REQ-012, EC-004): investigating → mitigating → resolved; resolved → reopened (back to investigating or mitigating). Then resolved → closed (D-019, REQ-013 Proposed); a resolved incident can still be reopened before closing.
Time: all timestamps stored in UTC; shown in viewer's local time. Audit: the timeline is the audit trail (append-only, no edit/delete). Retention: keep everything (A-09); no deletion feature in baseline.
Concurrency: first claim wins on action owner and lead (EC-001, conditional write); simultaneous updates are both kept, ordered by time (EC-007).

## Risks
- Technology choice is made without knowing the team's skills (OQ-13).
- Manual incident entry may defeat adoption (A-04); accepted for baseline, revisit via the DEC-013 seam.
- Placeholder severity definitions (OQ-08) carry into the UI text.
