# incident-core: Plan
Module: MOD-01 (approved G3). Status: **Proposed** (Gate B not yet requested). Templates from the FDE workspace do not exist (DEC-001); structure follows CLAUDE.md.

## Purpose
Owns the incident record and its lifecycle (see `DEPENDENCIES.md` for the module's scope and the REQ/BR/EC it covers). It is the root that MOD-02 to MOD-05 refer to.

## Dependencies
- Needs: none (`DEPENDENCIES.md`).
- Records events to MOD-03 through the `record` contract (DEC-011). That contract is owned by MOD-03 and is not yet written: OQ-15.
- Stack and data store: DEC-010, DEC-016.

## Out of scope
Actions (MOD-02), status updates and timeline storage (MOD-03), combined read view (MOD-04), review and export (MOD-05), accounts and login (cross-cutting, DEC-012), duplicate merging (EC-005).

## Steps and status
| Step | File | Status |
|---|---|---|
| Requirements | `requirements.md` | Drafted |
| Specification | `spec.md` | Drafted |
| Design | `design.md` | Drafted |
| Tests | `tests.md` | Drafted |
| Tasks | `tasks.md` | Drafted |
| Review | `review.md` | Self-review done; security/privacy and UX reviews not yet run |
| Gate B | `review.md` | Not requested; waits on OQ-15 and the pending reviews |

## Risks
- MOD-01 cannot be fully specified until the MOD-03 `record` contract exists (OQ-15).
- Placeholder severity criteria (OQ-08) appear in the UI text.
