# incident-view: Implementation notes
Owner of: deviations and decisions made while building MOD-04. Code: `src/incidentflow/incident_view/` (`domain.py`, `service.py`, `web.py`). Tests: `tests/incident_view/`.

| ID | Note | Related |
|---|---|---|
| IVN-01 | The overview reads each fact from its owner at request time and stores nothing. Reads happen in one explicit read transaction (a transaction already open is joined, not ended) | IV-F08 |
| IVN-02 | The timeline limit (20) is the constant `TIMELINE_SHOWN`; the full timeline page stays oldest first | OQ-29, D-031 |
| IVN-03 | "Last status update" is MOD-03's `last_updated`; the text and author shown come from the latest `update` entry, which carries that same time | D-021 |
| IVN-04 | The page says "Shown as of <time> UTC" with the server's clock to the second; times are UTC everywhere, plus elapsed words. This differs from ARCHITECTURE's "viewer's local time", recorded as a decision | OQ-30, D-031 |
| IVN-05 | MOD-01 change (IV-K5): the detail page and its forms moved unchanged to `/incidents/{id}/manage` (with a "Back to the overview" link); the list page and the `/` redirect moved to MOD-04; the temporary "Actions" link (AC-F05) was dropped. MOD-01's change routes keep their addresses and redirect to the overview with the result message. Four existing tests were pointed at the new address; nothing else about MOD-01's behaviour changed | OQ-27, D-031 |
| IVN-06 | While testing, an id too large for the database (for example 99999999999999999999) caused a server error on every page that takes an id, in all modules (it predates MOD-04). One handler in `main.py` now answers such ids with the readable "not found" page (404); a test covers the overview, manage, timeline, actions and action pages | IV-S04 |
| IVN-07 | No new styles were needed (IV-K6): the existing stylesheet covers the tables and sections. The overview uses no script | XC-14 |
| IVN-08 | The overview shows "All actions" twice (under the open actions and in the links at the end), both to the same page | IV-U05 |
| IVN-09 | The board calls `last_updated` and `open_for_incident` once per incident, as designed; at 200 incidents with 10 actions each it stays within the test's bound | IV-F07 |
| IVN-10 | MOD-05 change (RV-K6, approved at its Gate B): the overview shows a Review row and two links, and reads the review state in the same read transaction. The private read helper moved to `db.read_snapshot` (RVN-03). All MOD-04 tests pass unchanged | RV-F09 |
