# actions: Plan
Module: MOD-02 (approved G3). Status: **Proposed** (drafted 2026-12-22; Gate B not requested). Structure follows CLAUDE.md; FDE workspace templates do not exist (DEC-001).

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
| Specification | `spec.md` | Drafted; three points depend on OQ-24, OQ-25, OQ-26 |
| Design | `design.md` | Drafted |
| Tests | `tests.md` | Drafted |
| Tasks | `tasks.md` | Drafted |
| Review | `review.md` | Self-review, security/privacy and UX reviews done (design level) |
| Gate B | `review.md` | Not requested |

## Risks
- The owner rule is worded two ways in the approved baseline (BR-003 "exactly one owner"; EC-001 two people claiming at once): OQ-24.
- Edits and reopening need a new event type in a module that is already complete (OQ-25).
- This module lands after MOD-01 and MOD-03 are complete: it must reuse their guards, message keys and error handling, not reinvent them.
