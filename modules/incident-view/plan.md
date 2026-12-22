# incident-view: Plan
Module: MOD-04 (approved G3). Status: **Implemented** (Gate B approved 2026-12-22; built 2026-12-23; Gate C accepted by the user 2026-12-23; module complete). Structure follows CLAUDE.md; FDE workspace templates do not exist (DEC-001).

## Purpose
The one place where anyone in the organisation sees an incident's status, who is doing what, when it was last updated and what has happened (REQ-005, REQ-008, D-008, PP-01). It reads what MOD-01, MOD-02 and MOD-03 own and combines it; it writes nothing and owns no table (`DEPENDENCIES.md`).

## Dependencies
- Reads MOD-01 (incident), MOD-02 (actions), MOD-03 (timeline, last updated) and MOD-06 (who is looking, for links only) (`DEPENDENCIES.md`). All four are built and accepted, so nothing here waits on another module.
- Is not read by any other module. MOD-05 `review` is independent of it (it will add its own review link later).
- Stack and store: DEC-016, DEC-010. Access: DEC-012, D-024 (reading needs no sign-in).

## Out of scope
Writing anything (each module keeps its own forms), the review and its "not done" marker (MOD-05, EC-008), export (MOD-05), notifications and integrations (DEC-013), search and filters, automatic page refresh, charts and metrics (A-05: no numeric targets).

## Steps and status
| Step | File | Status |
|---|---|---|
| Requirements | `requirements.md` | Drafted |
| Specification | `spec.md` | Drafted; OQ-27..OQ-30 answered (D-031) |
| Design | `design.md` | Drafted |
| Tests | `tests.md` | Drafted |
| Tasks | `tasks.md` | Drafted |
| Review | `review.md` | Design-level self-review, security/privacy and UX done (own review, DEC-001) |
| Gate B | `review.md` | Approved by the user 2026-12-22 |

## Risks
- The front door choice (D-031) changes the complete MOD-01: route move, redirects, tests (task IV-K5).
- "Owner(s)" in REQ-008 was ambiguous; D-031 reads it as the lead plus owners of open actions (PP-01).
- A page left open during an incident goes stale; the baseline has no auto-refresh (IV-F06).
