# Business Requirements
Owner of: `REQ-NNN`. Baseline approved by the user at G2, 2026-12-22. Actor is the on-call responder (SH-01) unless stated. Module grouping is deliberately absent (G3).

| ID | Requirement | Source | Blocked by | Status |
|---|---|---|---|---|
| REQ-001 | A responder can declare an incident capturing title, severity, declarer and declaration time. | D-013, D-011 | | Approved |
| REQ-002 | Severity is Sev1-Sev3; the declarer sets it and any responder can change it (see BR-001, BR-002). | D-011 | OQ-08 | Approved |
| REQ-003 | Responders can self-assign the incident lead role and individual actions; no separate commander role. | D-010 | | Approved |
| REQ-004 | A responder can post timestamped status updates on an incident. | D-014 | | Approved |
| REQ-005 | Anyone in the organisation can view a read-only incident status, including when it was last updated. | D-014, D-012 | | Approved |
| REQ-006 | A responder can create an action with one owner, a status (open/done) and an optional due date. | D-015, PP-01 | | Approved |
| REQ-007 | Actions remain open after the incident is closed and can be completed as follow-ups. | D-015 | | Approved |
| REQ-008 | Each incident shows its current owner(s), status and timeline together in one place. | D-008, PP-01 | | Approved |
| REQ-009 | The system records an incident timeline automatically from events (declaration, severity changes, updates, action changes, resolution). | D-016 | | Approved |
| REQ-010 | After an incident, responders can complete a short blameless review: summary, impact, root cause, what went well, what went badly, follow-up actions. | D-016 | | Approved |
| REQ-011 | The timeline and review can be exported or copied as text. | D-016 | | Approved |
| REQ-012 | A responder can record what is affected and the impact of the incident, and move it through investigating / mitigating / resolved. | D-009, D-017 | | Approved |

Non-functional requirements (availability, performance, audit) are not yet defined: OQ-11.

Post-baseline addition (from D-019, answers OQ-14); approved by the user 2026-12-22:
| ID | Requirement | Source | Blocked by | Status |
|---|---|---|---|---|
| REQ-013 | A responder can close a resolved incident; closing is recorded in the timeline and does not close open actions (BR-004). Closed is a state after resolved. | D-019 | | Approved |

Post-baseline addition (from D-022, access module); approved by the user 2026-12-22:
| ID | Requirement | Source | Blocked by | Status |
|---|---|---|---|---|
| REQ-014 | Each person who changes an incident is identified, and every change is attributed to that person; only responders can make changes (BR-006). | D-022, DEC-012 | OQ-20 (reading only) | Approved |
