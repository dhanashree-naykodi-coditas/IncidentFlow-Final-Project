# incident-core: Tests
Owner of: test scenarios and (later) results. Status: Approved (Gate B, 2026-12-22). Layers: unit for domain rules; integration for service + database; a few end-to-end page checks. No tests are run before implementation (Gate B).

| ID | Scenario | Expected | Covers |
|---|---|---|---|
| IC-T01 | Declare with title, Sev2 | Incident saved, status investigating, declarer and time set, declared event recorded | R01, R07 |
| IC-T02 | Declare with blank title / severity Sev4 | Rejected, nothing saved | R01 |
| IC-T03 | Change Sev2 to Sev1 | Updated; event has old and new | R02, EC-003 |
| IC-T04 | Set affected service and impact | Saved; event recorded | R03 |
| IC-T05 | Each allowed status transition | Applied; event recorded | R04 |
| IC-T06 | Each disallowed transition (e.g. investigating to closed, closed to anything) | Rejected | R04 |
| IC-T07 | Resolve, reopen, resolve again | Both resolutions and the reopen remain in timeline | EC-004 |
| IC-T08 | Two simultaneous lead claims | Exactly one succeeds; loser sees the owner | R05, EC-001 |
| IC-T09 | Another responder reassigns the lead | Applied and recorded | R05, EC-002 |
| IC-T10 | Close with open actions and no review | Closed; actions untouched | R06, EC-006, EC-008 |
| IC-T11 | Non-responder attempts any change | Rejected; can still view | R08 |
| IC-T12 | Timeline write fails during a change | Change rolled back | R07 |
| IC-T13 | Two simultaneous severity changes | Both applied in order, events list true old values | spec Concurrency |

Results: none yet.

Added after the security/UX review (proposed with the design update):
| ID | Scenario | Expected | Covers |
|---|---|---|---|
| IC-T14 | Form submits another person as declarer, lead or actor | Ignored; the signed-in person is used | XC-03 |
| IC-T15 | State-changing request without or with a wrong token | Rejected, nothing saved | XC-04 |
| IC-T16 | Title, service or impact containing markup | Shown as text, not run | XC-05 |
| IC-T17 | Close an incident: no confirmation vs confirmation | Close only happens after confirmation | IC-U03 |
| IC-T18 | Status page for a given status | Offers only the valid next statuses | IC-U02 |

Results (2026-12-22, `pytest tests`): **all pass.** incident-core scenarios IC-T01..T13 are in `tests/incidents/test_incidents.py` (31 test cases, transition scenarios run for every allowed and every disallowed pair; IC-T08 and IC-T13 use real threads and separate connections), IC-T14..T18 plus access rules in `tests/incidents/test_incident_web.py`. Checked by deliberately breaking the code in three places (CSRF on a route, first-claim-wins on the lead, the closed-incident rule): the tests failed each time. Partial: **IC-T10** checks that closing works without a review and no action/review tables are touched; "open actions stay open" can only be proven once MOD-02 exists. Whole suite: 96 passed (access 27, incident-core 31 + web, timeline, one live-server concurrency test).
### Tests added after the code review (2026-12-22, all pass)
`tests/incidents/test_review_fixes.py`: closed incident rejects severity, details, claim and reassign (service and pages, forms hidden); reopen makes it changeable again; rollback also for edit_details and reassign_lead; unknown update fields refused; details entries show old and new values and are escaped; an ended session is explained with a sign-in link and typed text is given back (escaped, no token or password); wrong token with a valid session says so; security headers on pages, static files and 404s; no inline script or style; busy database gives a readable 503 and keeps the text; bad id gives an HTML 404; result messages after changes and hostile message keys ignored; new labels and one screen-reader region. Whole suite: 116 passed.
