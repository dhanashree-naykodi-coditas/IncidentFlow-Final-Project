# timeline: Tasks
Status: Approved (Gate B, 2026-12-22). Gate B approved; implementation not started. Build order: MOD-01 domain and table first, then these, so `record` exists before MOD-01's event-recording task (incident-core IC-K4).

| ID | Task | Depends on | Tests | State |
|---|---|---|---|---|
| TL-K1 | TimelineEvent table, indexes, event-type constraint | design | TL-T03 | Not started |
| TL-K2 | `record` function with validation, caller's transaction | K1 | TL-T03..T05 | Not started |
| TL-K3 | Query: list_entries, last_updated | K1 | TL-T07, T08, T12 | Not started |
| TL-K4 | post_update service with responder and state checks | K2, MOD-01 | TL-T01, T02, T09, T10, T11 | Not started |
| TL-K5 | Web pages: update form, timeline list | K3, K4 | end-to-end subset of TL-T01..T12 | Not started |
| TL-K6 | Append-only guard test | K1 | TL-T06 | Not started |
| TL-K7 | Apply MOD-06 guards (`responder_dep`, `csrf_dep`) to the update route; escape output; update form behaviour (hint, count, closed incident) | K4, K5, MOD-06 | TL-T13..T17 | Not started |
