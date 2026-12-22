# access: Plan
Module: MOD-06 (added by the user, D-022). Status: **Approved** (Gate B approved by the user 2026-12-22; implemented; Gate C accepted 2026-12-22). Structure follows CLAUDE.md; FDE templates do not exist (DEC-001).

## Purpose
Owns people, the responder flag, sign-in and sessions, and tells every other module who the current person is and whether they may write (scope: `DEPENDENCIES.md`; requirement REQ-014, rule BR-006, decision DEC-012). Closes finding XC-01.

## Dependencies
- Needs: none. Every other module needs it (`DEPENDENCIES.md`). Build order: first.
- Stack and store: DEC-010, DEC-016.

## Out of scope
Single sign-on and external identity providers (DEC-012), self-registration, roles beyond responder/non-responder, audit of sign-ins beyond the session (the incident timeline is the audit trail, DEC-015).

## Steps and status
| Step | File | Status |
|---|---|---|
| Requirements | `requirements.md` | Drafted |
| Specification | `spec.md` | Drafted |
| Design | `design.md` | Drafted |
| Tests | `tests.md` | Drafted |
| Tasks | `tasks.md` | Drafted |
| Review | `review.md` | Self-review and security/UX walk-through done |
| Gate B | `review.md` | Approved by the user 2026-12-22 |

## Risks
- Most security-sensitive module; credentials over plain HTTP are addressed by D-023 (AX-S05).
- Open reading (D-024) means read screens in MOD-04 need no sign-in.
