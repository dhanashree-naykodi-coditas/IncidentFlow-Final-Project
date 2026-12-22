# incident-core: Tasks
Status: Approved (Gate B, 2026-12-22). Implemented 2026-12-22 (see implementation-notes.md); awaiting code review and Gate C. Order follows dependencies: MOD-01 first, but the MOD-03 `record` contract (accepted, D-021) must be built before IC-K4.

| ID | Task | Depends on | Tests | State |
|---|---|---|---|---|
| IC-K1 | Domain rules: validation and transitions | spec | IC-T02, T06 | Done |
| IC-K2 | Incident table and repository | design | IC-T01 | Done |
| IC-K3 | Service operations except event recording | K1, K2 | IC-T03..T05, T08, T10 | Done |
| IC-K4 | Event recording through MOD-03 contract, same transaction | K3, TL-K2 | IC-T01, T07, T12 | Done |
| IC-K5 | Responder check from access layer | DEC-012 | IC-T11 | Done |
| IC-K6 | Web pages: declare, edit, status, lead | K3 | IC-T01..T11 (end-to-end subset) | Done |
| IC-K7 | Concurrency tests (claims, severity) | K3 | IC-T08, T13 | Done |
| IC-K8 | Apply MOD-06 guards (`responder_dep`, `csrf_dep`) to every write route; escape all output; confirmation before close; offer only valid next statuses | K6, MOD-06 | IC-T14..T18 | Done |
