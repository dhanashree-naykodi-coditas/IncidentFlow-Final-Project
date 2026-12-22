# actions: Plan
Module: MOD-02 (approved G3). Status: **Implemented** (Gate B approved 2026-12-22; built 2026-12-22; Gate C accepted by the user 2026-12-22; module complete). Structure follows CLAUDE.md; FDE workspace templates do not exist (DEC-001).

## Purpose
Owns actions: follow-up tasks raised during or after an incident, each with at most one owner, a status (open/done) and an optional due date (scope: `DEPENDENCIES.md`). It records every change to the timeline through the MOD-03 `record` contract (DEC-011) and keeps working after an incident is closed (REQ-007).

## Dependencies
- Needs MOD-01 (an action belongs to an incident), MOD-03 (`record`, built and accepted) and MOD-06 (responder check, actor identity, built and accepted) (`DEPENDENCIES.md`).
- Is read by MOD-04 (combined view) and MOD-05 (follow-up actions in the review); it never calls them.
- Stack and store: DEC-010, DEC-016. Access: DEC-012, D-024.

## Out of scope
Incident lifecycle and lead role (MOD-01), the timeline itself (MOD-03), combined view (MOD-04), review and export (MOD-05), reminders or notifications (DEC-013), several owners per action, sub-tasks, comments on actions.

## Steps and status
| Step | File | Status |
|---|---|---|
| Requirements | `requirements.md` | Drafted |
| Specification | `spec.md` | Drafted; open points answered (D-029) |
| Design | `design.md` | Drafted |
| Tests | `tests.md` | Drafted |
| Tasks | `tasks.md` | Drafted |
| Review | `review.md` | Self-review, security/privacy and UX reviews done (design level) |
| Gate B | `review.md` | Approved by the user 2026-12-22 |

## Risks
- The owner rule is worded two ways in the approved baseline; D-029 reads BR-003 as "never more than one owner" (keep in mind if the client says otherwise).
- Edits need a new event type in a module that is already complete (task AC-K1, including the existing-database question, TL-N02).
- This module lands after MOD-01 and MOD-03 are complete: it must reuse their guards, message keys and error handling, not reinvent them.
