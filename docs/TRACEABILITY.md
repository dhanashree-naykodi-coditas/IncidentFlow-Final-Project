# Traceability
Chain: discovery statement (D-) → requirement (REQ-) → spec → design → task → test. Rows are added as artefacts are created; gaps are reviewed at each gate.

| Discovery | Requirement | Module | Spec | Design | Task | Test | Status |
|---|---|---|---|---|---|---|---|
| D-013, D-011 | REQ-001 | MOD-01  | - | - | - | - | Approved |
| D-011 | REQ-002 | MOD-01  | - | - | - | - | Approved |
| D-010 | REQ-003 | MOD-01, MOD-02  | - | - | - | - | Approved |
| D-014 | REQ-004 | MOD-03  | - | - | - | - | Approved |
| D-014, D-012 | REQ-005 | MOD-04  | - | - | - | - | Approved |
| D-015 | REQ-006 | MOD-02  | - | - | - | - | Approved |
| D-015 | REQ-007 | MOD-02  | - | - | - | - | Approved |
| D-008 | REQ-008 | MOD-04  | - | - | - | - | Approved |
| D-016 | REQ-009 | MOD-03  | - | - | - | - | Approved |
| D-016 | REQ-010 | MOD-05  | - | - | - | - | Approved |
| D-016 | REQ-011 | MOD-05  | - | - | - | - | Approved |
| D-009, D-013, D-017 | REQ-012 | MOD-01  | - | - | - | - | Approved |
| D-019 | REQ-013 | MOD-01 | - | - | - | - | Approved |
| REQ-001, 002, 003 (lead), 012, 013 | MOD-01 | incident-core | modules/incident-core/spec.md | modules/incident-core/design.md | modules/incident-core/tasks.md | modules/incident-core/tests.md | Implemented, tests pass, complete (Gate C accepted 2026-12-22) |
| REQ-004, 009 | MOD-03 | timeline | modules/timeline/spec.md | modules/timeline/design.md | modules/timeline/tasks.md | modules/timeline/tests.md | Implemented, tests pass, complete (Gate C accepted 2026-12-22) |
| D-022 | REQ-014 | MOD-06 | modules/access/spec.md | modules/access/design.md | modules/access/tasks.md | modules/access/tests.md | Complete: implemented, 27 tests pass, Gate C accepted |
| REQ-003 (action self-assign), 006, 007 | MOD-02 | actions | modules/actions/spec.md | modules/actions/design.md | modules/actions/tasks.md | modules/actions/tests.md | Implemented, tests pass, code review done (Low findings accepted, D-030), Gate C accepted 2026-12-22 (complete) |
| REQ-005, 008 (BR-006 read side, EC-004, 006) | MOD-04 | incident-view | modules/incident-view/spec.md | modules/incident-view/design.md | modules/incident-view/tasks.md | modules/incident-view/tests.md | Drafted (Proposed); OQ-27..OQ-30 answered (D-031); Implemented, tests pass, code review done (Low findings accepted, D-032), Gate C accepted 2026-12-23 (complete) |
| REQ-010, 011 (BR-005, EC-008) | MOD-05 | review | modules/review/spec.md | modules/review/design.md | modules/review/tasks.md | modules/review/tests.md | Drafted (Proposed); OQ-31..OQ-34 answered (D-033); Approved (Gate B 2026-12-23); built 2026-12-23, 271 tests pass; code review done, RV-CR-01..05 fixed, RV-CR-06 left as is; Gate C pending |
