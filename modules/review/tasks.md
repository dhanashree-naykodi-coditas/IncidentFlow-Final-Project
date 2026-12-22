# review: Tasks
Status: Proposed. Gate B requested 2026-12-23, awaiting approval. Order follows dependencies; MOD-01, MOD-02, MOD-03, MOD-04 and MOD-06 are complete, so nothing waits on another module (the questions OQ-31 to OQ-34 are answered, D-033).

| ID | Task | Depends on | Tests | State |
|---|---|---|---|---|
| RV-K1 | MOD-03 change (D-033): add event types `review_completed` and `review_reopened` and their wording in `describe`; update MOD-03's spec, tests and notes (the older-database rebuild already handles new types) | D-033 | RV-T27 | Not started |
| RV-K2 | Domain: field list and labels, length and blank rules, the status gate, the export formatter with indented free text | spec | RV-T02, T03, T22 | Not started |
| RV-K3 | Review table and repository (conditional update on the version) | design | RV-T01, T11 | Not started |
| RV-K4 | Service: save, complete, reopen, read functions, export text (one read transaction) | K1, K2, K3 | RV-T01..T15, T19..T21, T25 | Not started |
| RV-K5 | Pages and routes: review page, save, reopen, export (inline and download), notices, one stylesheet rule that keeps line breaks | K4 | RV-T16..T18, T23, T24, T28 | Not started |
| RV-K6 | Changes to complete modules: MOD-04 overview gets a Review row and an Export link (template and tests); MOD-06 `DRAFT_FIELDS` and labels gain the review field names; schema initialisation and router in `main.py` | K5 | RV-T16, T26 | Not started |
| RV-K7 | Concurrency and live-server tests | K5 | RV-T11, T29 | Not started |
| RV-K8 | Implementation notes; PROGRESS and TRACEABILITY; results into `tests.md` | all | - | Not started |
