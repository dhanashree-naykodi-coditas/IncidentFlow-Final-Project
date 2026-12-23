# timeline: Implementation notes
Owner of: deviations and decisions made while building MOD-03. Code: `src/incidentflow/timeline/`. Tests: `tests/timeline/`, `tests/test_live_concurrency.py`.

| ID | Note | Related |
|---|---|---|
| TL-N01 | Append-only is also enforced by database triggers (update and delete abort), stronger than the spec's code-only wording | timeline-R03, XC-08 |
| TL-N02 | The allowed event types are a database CHECK list. Adding a MOD-02 type later needs a schema change (SQLite cannot alter a CHECK); fine at evaluation scale, a migration step is needed if data must be kept | TL-F03 |
| TL-N03 | The timeline page lists oldest first with times labelled UTC; the final order choice stays with MOD-04's spec | TL-U05 |
| TL-N04 | The character counter is a small script served from `/static/counter.js` (no inline script, XC-14); the 2000-character limit also applies without it (form attribute and server check). Screen readers are told only at 100, 50, 10 and 0 characters left | TL-U02, TL-CR-02 |
| TL-N05 | `last_updated` uses `update` entries only, else declaration time (D-021) | OQ-17 |
| TL-N06 | `record` never commits; callers' transactions decide. `post_update` opens its own transaction | DEC-011 |
| TL-N07 | No paging: a very long timeline is shown in full | A-09 |
| TL-N08 | Deviation from design: `record` and `post_update` read MOD-01's repository directly (existence and status of an incident) instead of asking a MOD-01 interface. Found in code review (TL-CR-03); accepted by you 2026-12-22 (D-028) | design Requires |
| TL-N09 | `describe` shows old and new values for details changes, each shortened to 120 characters with "..."; the full values stay in the stored entry | TL-CR-01 |
| TL-N10 | MOD-02 change (D-029): new type `action_details_changed`; an older database is rebuilt once at start (see actions AN-06), the one sanctioned rewrite of the table, entries copied unchanged and still append-only afterwards | TL-N02 |
| TL-N11 | `describe` now gives readable sentences for all four action events and tolerates missing details (TL-CR-05 fixed) | TL-CR-05 |
| TL-N12 | MOD-05 change (D-033, RV-K1): new event types `review_completed` and `review_reopened` and their wording; the existing rebuild brings an older database up to date | OQ-33 |
| TL-N13 | The shared counter script (`/static/counter.js`) now also binds any textarea marked `data-counter` (used by the review fields). The update box on the timeline page is unchanged and its test still passes | RVN-13 |
