# incident-view: Tasks
Status: Proposed. Gate B requested 2026-12-22, awaiting approval. Order follows dependencies; MOD-01, MOD-02, MOD-03 and MOD-06 are complete, so nothing waits on another module.

| ID | Task | Depends on | Tests | State |
|---|---|---|---|---|
| IV-K1 | Domain: elapsed-time wording, overdue count helper | spec | IV-T04 | Not started |
| IV-K2 | Service: `overview` and `board` read models, one read transaction, injected clock | K1 | IV-T02, T03, T05, T06, T09, T12, T16, T18 | Not started |
| IV-K3 | Overview page and route (`GET /incidents/{id}`), all sections and links | K2 | IV-T01, T07, T08, T10, T11, T14, T15, T17, T19, T20 | Not started |
| IV-K4 | Incident list page (`GET /incidents` and `/`) | K2 | IV-T12, T13 | Not started |
| IV-K5 | MOD-01 change (D-031): move change forms to `/incidents/{id}/manage`, point redirects at the overview, drop the temporary Actions link, move MOD-01's tests, update MOD-01's notes and spec | K3, K4 | IV-T23, existing IC tests | Not started |
| IV-K6 | Styles for the new tables and sections in the existing stylesheet; no script | K3 | IV-T19 | Not started |
| IV-K7 | Live-server test and the evaluation-scale list test | K3, K4 | IV-T21, T22 | Not started |
| IV-K8 | Implementation notes; PROGRESS and TRACEABILITY; results into `tests.md` | all | - | Not started |
