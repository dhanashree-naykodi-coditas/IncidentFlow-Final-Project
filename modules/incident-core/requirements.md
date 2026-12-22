# incident-core: Requirements
Owner of: module-level requirement refinements only. Project requirements stay in `docs/requirements/` and are referenced by ID, not copied. Status: Approved (Gate B, 2026-12-22).

| ID | Refines | Module-level statement (what this module must satisfy) | Status |
|---|---|---|---|
| incident-core-R01 | REQ-001, BR-001 | Declaration records title, severity, declarer, declared time; rejects anything else as severity | Proposed |
| incident-core-R02 | REQ-002, BR-002, EC-003 | Any responder can change severity; each change is recorded (old and new) | Proposed |
| incident-core-R03 | REQ-012 | Affected service and impact can be recorded and edited | Proposed |
| incident-core-R04 | REQ-012, REQ-013, EC-004 | Status moves investigating, mitigating, resolved, closed per the allowed transitions in `spec.md`; a resolved incident can be reopened | Proposed |
| incident-core-R05 | REQ-003, EC-001, EC-002 | One optional lead; first claim wins; any responder can reassign | Proposed |
| incident-core-R06 | REQ-013, BR-004, EC-006, EC-008 | Closing never closes actions and does not require a completed review | Proposed |
| incident-core-R07 | REQ-009 | Every state change in R01-R06 is recorded through the MOD-03 contract in the same transaction | Proposed |
| incident-core-R08 | BR-006 | Only responders change an incident; everyone in the organisation can read | Proposed |

Gaps are logged in `docs/OPEN_QUESTIONS.md` (none open: OQ-15 answered as D-021, OQ-16 as D-020), not decided here.
