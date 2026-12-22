# actions: Tasks
Status: Approved (Gate B, 2026-12-22). Gate B approved by the user 2026-12-22; nothing is built yet. Order follows dependencies. MOD-01, MOD-03 and MOD-06 are complete, so nothing here waits on another module except the MOD-03 change in AC-K1 (unblocked: D-029).

| ID | Task | Depends on | Tests | State |
|---|---|---|---|---|
| AC-K1 | MOD-03 change (D-029): add event type `action_details_changed` to the allowed list and the stored check; add due date to the `action_created` payload; update the MOD-03 spec, tests and implementation notes; handle the existing database (a type list in a stored check cannot be altered in place, TL-N02) | D-029 answered | TL-T03 (extended), AC-T12 | Not started |
| AC-K2 | Domain rules: title and due-date validation, overdue rule | spec | AC-T03, T04, T22 | Not started |
| AC-K3 | Action table and repository | design | AC-T01 | Not started |
| AC-K4 | Service: create, claim, reassign, set status, edit, with one transaction and the timeline `record` call each | K1, K2, K3 | AC-T01..T12, T17 | Not started |
| AC-K5 | Read functions: get, list for incident, open for incident, ordering | K3 | AC-T21 | Not started |
| AC-K6 | Independence from incident status; closing leaves actions; complete the IC-T10 test | K4 | AC-T13..T15 | Not started |
| AC-K7 | Responder check and actor from the session (MOD-06 guards) | K4 | AC-T16, T18 | Not started |
| AC-K8 | Web pages: list and create form; one page per action with reassign and edit; result messages; shared error pages | K4, K5, K7 | AC-T19..T24 | Not started |
| AC-K9 | Link to the actions list from the incident page (small change to MOD-01); new result-message keys in the shared list; schema initialisation in `main.py` | K8 | AC-T24 | Not started |
| AC-K10 | Concurrency tests: claims, live-server run | K4 | AC-T07, T25 | Not started |
