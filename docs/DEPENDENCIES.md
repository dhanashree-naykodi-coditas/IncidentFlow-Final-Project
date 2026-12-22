# Module List and Dependencies
Owner of: `MOD-NN` and module dependencies. Status: **Approved** by the user at G3, 2026-12-22 (five-module list); MOD-06 added by the user's choice in chat 2026-12-22 (answer to OQ-18a, D-022). Modules are grouped by data ownership and change reason, not by the problem statement's five verbs. Technology and architecture are G4.

## Modules
| ID | Module (folder name) | Responsibility | Requirements | Rules | Edge cases | Status |
|---|---|---|---|---|---|---|
| MOD-01 | `incident-core` | Incident record and lifecycle: declare, severity, affected service/impact, status (investigating/mitigating/resolved), reopen, close, lead role | REQ-001, 002, 012, 013, 003 (lead role) | BR-001, 002 | EC-003, 004, 005 (note only) | Approved |
| MOD-02 | `actions` | Actions: one owner, open/done, optional due date, reassignment, follow-ups after close | REQ-006, 007, 003 (action self-assign) | BR-003, 004 | EC-001, 002, 006 | Approved |
| MOD-03 | `timeline` | Status updates and the automatic event timeline, ordered by time | REQ-004, 009 | BR-002 (recording of changes) | EC-007 | Approved |
| MOD-04 | `incident-view` | Read-only combined view of owner(s), status, timeline and last-updated for all org members | REQ-005, 008 | BR-006 (read side) | none | Approved |
| MOD-05 | `review` | Blameless post-incident review and text export of timeline and review | REQ-010, 011 | BR-005 | EC-008 | Approved |
| MOD-06 | `access` | People, responder flag, sign-in, session; supplies the current person and responder check to every other module | REQ-014 (Proposed) | BR-006, DEC-012 | none | Approved |

Cross-cutting, not a module: non-functionals (DEC-015). The access model is module MOD-06.
Coverage: REQ-001..013 each map to at least one module. REQ-003 is split between MOD-01 (lead role) and MOD-02 (actions).

## Dependencies ("needs" means the module cannot work without the other)
| Module | Needs | Why |
|---|---|---|
| MOD-06 | none | Owns people and sign-in; everyone else asks it who the current person is |
| MOD-01 | MOD-06 | Responder check, declarer and actor identity |
| MOD-01 (data) | none | Owns the incident identity everyone else refers to |
| MOD-02 | MOD-01, MOD-06 | Every action belongs to an incident |
| MOD-03 | MOD-01, MOD-06 | Updates and events belong to an incident |
| MOD-01, MOD-02 | records events to MOD-03 | REQ-009: declaration, severity, action and resolution changes appear in the timeline. One-way "records to" link, no data read back; mechanism is OQ-12 (G4) |
| MOD-04 | MOD-01, 02, 03, 06 | Reads and combines their data; writes nothing |
| MOD-05 | MOD-01, 02, 03, 06 | Review references the incident, its actions (follow-ups) and the timeline (export) |

## Proposed build order (for Gate B sequencing, Phase 5)
1. MOD-06 `access`
2. MOD-01 `incident-core`
3. MOD-03 `timeline` (so later modules can record events)
4. MOD-02 `actions`
5. MOD-04 `incident-view` and MOD-05 `review` (independent of each other; either order)

## Alternatives considered
- **3 modules** (core+timeline, actions, view+review): fewer interfaces, but mixes write and read concerns and hides the timeline's cross-cutting role.
- **Single module**: simplest for evaluation-scale code, but gives no module-level SDD and no traceable boundaries.
