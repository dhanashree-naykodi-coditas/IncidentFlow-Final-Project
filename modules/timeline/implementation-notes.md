# timeline: Implementation notes
Owner of: deviations and decisions made while building MOD-03. Code: `src/incidentflow/timeline/`. Tests: `tests/timeline/`, `tests/test_live_concurrency.py`.

| ID | Note | Related |
|---|---|---|
| TL-N01 | Append-only is also enforced by database triggers (update and delete abort), stronger than the spec's code-only wording | timeline-R03, XC-08 |
| TL-N02 | The allowed event types are a database CHECK list. Adding a MOD-02 type later needs a schema change (SQLite cannot alter a CHECK); fine at evaluation scale, a migration step is needed if data must be kept | TL-F03 |
| TL-N03 | The timeline page lists oldest first with times labelled UTC; the final order choice stays with MOD-04's spec | TL-U05 |
| TL-N04 | The character counter is a few lines of inline script; the 2000-character limit also applies without it (form attribute and server check) | TL-U02 |
| TL-N05 | `last_updated` uses `update` entries only, else declaration time (D-021) | OQ-17 |
| TL-N06 | `record` never commits; callers' transactions decide. `post_update` opens its own transaction | DEC-011 |
| TL-N07 | No paging: a very long timeline is shown in full | A-09 |
| TL-N08 | Deviation from design: `record` and `post_update` read MOD-01's repository directly (existence and status of an incident) instead of asking a MOD-01 interface. Found in code review (TL-CR-03); awaiting your acceptance | design Requires |
