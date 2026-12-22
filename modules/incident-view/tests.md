# incident-view: Tests
Owner of: scenarios and (later) results. Status: Approved (Gate B, 2026-12-22). No tests are run before implementation. Scenarios marked (OQ-n) follow your answers D-031.

| ID | Scenario | Expected | Covers |
|---|---|---|---|
| IV-T01 | A signed-out reader opens an incident's overview | Status, severity, lead, service, impact, declared by and at are all shown; no form or button | R01, R02, R07 |
| IV-T02 | Incident with updates; incident with none | First: time, elapsed words, author and text of the latest status update. Second: "No status update yet" and the declaration time with elapsed words | R03 |
| IV-T03 | Severity change, lead change and action changes after the last status update | "Last status update" does not move (MOD-03 meaning, D-021); the timeline shows the changes | R03 |
| IV-T04 | Elapsed wording at 59 s, 60 s, 59 min, 60 min, 23 h, 24 h, 3 days, and a time in the future | "less than a minute ago", "1 minute ago", "59 minutes ago", "1 hour ago", "23 hours ago", "1 day ago", "3 days ago", "just now" | R03 |
| IV-T05 | Lead plus actions owned by two people, one overdue, one unowned (OQ-28) | Lead named; each person with open and overdue counts; "Nobody yet" with the unowned count; none open reads "No open actions" | R04 |
| IV-T06 | Open and done actions on one incident | Only open actions listed, in MOD-02 order; "Overdue" word only where the rule says; done count stated with a link | R04, R05 |
| IV-T07 | Closed incident with open actions | Heading "Follow-ups still open"; the actions are listed | R05, EC-006 |
| IV-T08 | Resolved, reopened incident | The timeline shows the closing and the reopening, nothing hidden | R09, EC-004 |
| IV-T09 | 25 entries; 5 entries (OQ-29) | 25: latest 20 newest first, "Showing the latest 20 of 25", link to the full timeline. 5: all, no "more" line | R01 |
| IV-T10 | Every event type present | Readable sentences from MOD-03; no raw data shown | R01 |
| IV-T11 | Markup in title, service, impact, update text, action title and person name | Shown as text on the overview and the list; nothing runs | R01, IV-S02 |
| IV-T12 | List with open, resolved and closed incidents | Every incident listed; not-closed first, newest first within each group; last update and open counts right | R06 |
| IV-T13 | No incidents | "No incidents yet." and the right note for responders and readers | R06 |
| IV-T14 | Responder, non-responder and signed-out views | Links to change forms only for responders; the others see the sign-in note; "Full timeline" and "All actions" for all; no `<form>` on the overview for anyone | R02, R07 |
| IV-T15 | Unknown id, non-numeric id | Readable 404 page, no server error | R02 |
| IV-T16 | Open the overview and the list, then compare every table before and after | No row changed or added (a GET writes nothing) | R07, IV-S03 |
| IV-T17 | The page shows "as of <time> UTC" from the injected clock | Time matches; page says to reload | R08 |
| IV-T18 | Reads happen inside one read transaction | The connection reports a transaction during each module read; none left open afterwards | IV-F08 |
| IV-T19 | Security headers and no inline script or style (as AC-T24) | Headers present; no `<script>`, `<style>`, `style=` | XC-14 |
| IV-T20 | Structure: one h1, h2 per section in order, captions, header scopes, status and "Overdue" as words | Present | IV-U01 |
| IV-T21 | Six readers load the overview and list while six responders post updates and change actions on a real server | No server errors; every page complete; no page shows a half-applied change | R01, R02 |
| IV-T22 | 200 incidents with 10 actions each: load the list | Loads within 5 seconds (generous bound; measured time is recorded) | IV-F07 |
| IV-T23 | Change forms at the new address (D-031): each MOD-01 change works from `/incidents/{id}/manage` and lands on the overview with its result message; a reader sees the sign-in note | As before the move | R07, IV-F01 |
Results (2026-12-23, `pytest tests`): **all pass, 208 in the whole suite** (38 new). Service scenarios (IV-T02..T06, T09, T12, T17, T18 and the wording rules) are in `tests/incident_view/test_view.py`; page scenarios (IV-T01, T07, T08, T10, T11, T13..T16, T19, T20, T22, T23) in `tests/incident_view/test_view_web.py`; IV-T21 in `tests/incident_view/test_live_view.py` (six readers and six responders at once against a real server: no server errors, all 120 pages complete, and on every overview the people's open counts add up to the open-actions table). IV-T22: the list of 200 incidents with 10 actions each loads in well under the 5-second bound (the measured time is printed by the test). IV-T18 checks the reads sit inside one transaction and that none is left open. Checked by deliberately breaking the code in seven places (no read transaction, "last updated" taken from any entry, done actions listed as open, list order, the huge-id handler, an unescaped title, oldest-first timeline): tests failed each time. Not checked: a real browser or screen reader; structure and text only.
