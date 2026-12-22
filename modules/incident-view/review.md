# incident-view: Review
Status: **Gate B approved by the user, 2026-12-22.** External checklists do not exist here (DEC-001); this is my own design-level reading, not a formal checklist run. Findings are Proposed until you agree. Critical findings block Gate B.

## Reviews done
| Review | Result |
|---|---|
| Requirements gap check (REQ-005, REQ-008; BR-006; EC-004, 006; D-008, D-014; PP-01) | Each maps to a module requirement and at least one test. Four ambiguities found: IV-F01 to IV-F04 |
| Consistency with MOD-01, MOD-02, MOD-03 and MOD-06 | Every fact comes from an existing read function; no new function needed in those modules. "Last updated" keeps the MOD-03 meaning (D-021); overdue keeps MOD-02's rule; timeline wording is MOD-03's. One place overlaps: MOD-01's detail and list pages and this module's pages show the same facts (IV-F01) |
| Security/privacy (design level) | Section below |
| UX and accessibility (design level) | Section below |

## Findings
| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| IV-F01 | Two pages already show an incident: MOD-01's list and detail pages (the detail page carries the change forms). A combined read-only view either replaces them as the front door or sits beside them as a third page. Replacing means changing the complete MOD-01 | Medium | OQ-27: recommend option C (this module owns `/incidents/{id}` and `/incidents`; MOD-01's forms move to `/incidents/{id}/manage`). Option A: a new page `/incidents/{id}/overview`, nothing in MOD-01 changes but a link | Closed: recommended answer accepted by you (D-031) |
| IV-F02 | REQ-008 says "current owner(s)". An incident has one lead (MOD-01) and actions have owners (MOD-02); the baseline does not say which is meant. PP-01 (people cannot see who is doing what) suggests both | Medium | OQ-28: show the lead and the owners of open actions with counts, and flag actions nobody owns | Closed: recommended answer accepted by you (D-031) |
| IV-F03 | The timeline order was deferred to this module (TL-U05). An incident that runs for hours has a long timeline | Medium | OQ-29: newest first, latest 20 on the overview, link to the full timeline (which stays oldest first) | Closed: recommended answer accepted by you (D-031) |
| IV-F04 | The approved architecture says times are "shown in viewer's local time"; every page built so far shows UTC, labelled, and you accepted that for MOD-03 (TL-N03). The combined view is where times matter most | Medium | OQ-30: keep UTC, labelled, and add elapsed words; record the difference from ARCHITECTURE | Closed: recommended answer accepted by you (D-031) |
| IV-F05 | "Last status update" moves only on status updates (D-021). An incident with many field or action changes but no status update shows an old time | Low | Accept; one indicator only (D-014), the timeline shows everything else | Approved (Gate B) |
| IV-F06 | The page is a snapshot. A page left open during an incident goes stale | Low | "Shown as of" line and a reload instruction; no auto-refresh in the baseline (it also affects screen readers) | Approved (Gate B) |
| IV-F07 | The list reads each incident's last update and actions one by one (many small queries) | Low | Accept at evaluation scale (D-012, A-09); test IV-T22 measures it | Approved (Gate B) |
| IV-F08 | Reading four modules in separate steps could show a summary and a timeline that disagree if a change lands between the reads | Low | One read transaction per page (designed in, test IV-T18) | Approved (Gate B) |
| IV-F09 | The review and its "not done" marker (EC-008) are not shown; MOD-05 is independent of this module | Low | MOD-05 adds its own link and marker when built | Approved (Gate B) |
| IV-F10 | The list order (not-closed first, then newest first) has no baseline source | Low | Accept as a proposal; easy to change | Approved (Gate B) |

## Security/privacy review (design level)
Method and the shared findings XC-01..XC-15 are owned by `modules/incident-core/review.md`; they apply here and are not copied.

Data inventory: nothing new is stored. The pages show incident text, names of the lead, action owners and update authors, action titles and timeline entries, all already readable by anyone who can reach the app (D-024, AX-S08).

| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| IV-S01 | The list and overview put names and free text on one screen for anyone who can reach the app, closed incidents included | Low | Accepted already by D-024 and AX-S08; no new data. HTTPS rule (D-023) applies | Approved (Gate B) |
| IV-S02 | Free text and names are shown to many people: script injection if output is not escaped (XC-05) | Medium | Escape all output; no `safe` filter; test IV-T11 | Approved (Gate B) |
| IV-S03 | The pages must never change data on a GET, or a link, a crawler or a prefetch could change an incident | Medium | No write function is imported by this module; test IV-T16 compares every table before and after | Approved (Gate B) |
| IV-S04 | A bad or huge id in the address could cause a server error | Low | Non-numeric and unknown ids give a readable 404 (IV-T15) | Approved (Gate B) |
| IV-S05 | Result messages come from the address (`?done=`) | Low | Only the shared fixed keys are shown, never the typed value (existing pattern) | Approved (Gate B) |
| IV-S06 | Security headers and no inline script or style | Low | Already applied to every response (XC-14); test IV-T19 | Approved (Gate B) |

## UX and accessibility review (design level)
| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| IV-U01 | Status, severity and "Overdue" must not rely on colour; tables need captions and header scopes; headings in order; keyboard-only use (XC-11) | Medium | Words everywhere, structure tested in IV-T20 | Approved (Gate B) |
| IV-U02 | The first screen must answer "what is happening, who is on it, when was it last updated" without scrolling | Medium | Section order: summary, last status update, who is doing what, then actions and timeline | Approved (Gate B) |
| IV-U03 | A stale page misleads during an incident | Low | "Shown as of" line (IV-F06) | Approved (Gate B) |
| IV-U04 | Empty parts must say so in words | Low | "No status update yet", "No open actions", "No entries", "No incidents yet" | Approved (Gate B) |
| IV-U05 | Readers see no controls and may not know why | Low | A note that signing in as a responder is needed to change anything | Approved (Gate B) |
| IV-U06 | A long timeline buries the latest news | Low | Newest first, latest 20, link to all (OQ-29) | Approved (Gate B) |
| IV-U07 | Laptop width only (D-026) | Low | No narrow-screen layout | Approved (Gate B) |

## Result
No Critical or High finding. The four Medium findings IV-F01 to IV-F04 are closed by your answers (D-031); the Medium security and UX findings are designed in. No question is open; Gate B can be requested.
## Gate B request (2026-12-22)
State for your decision:
- **Documents:** all seven are present (`plan`, `requirements`, `spec`, `design`, `tests`, `tasks`, `review`), written to the approved baseline (REQ-005, REQ-008, BR-006, EC-004, EC-006) and your answers D-031. Nine requirements, 23 test scenarios (IV-T01 to T23), 8 tasks (IV-K1 to K8).
- **Questions:** none open. OQ-27 to OQ-30 are answered (D-031).
- **Findings:** no Critical or High. IV-F01 to IV-F04 (Medium) are closed by D-031. The Medium security and UX findings IV-S02, IV-S03, IV-U01 and IV-U02 are designed in. Approving Gate B approves these as designed in and accepts the Low findings as proposed: IV-F05 to IV-F10, IV-S01, IV-S04 to IV-S06, IV-U03 to IV-U07.
- **Dependencies:** MOD-01, MOD-02, MOD-03 and MOD-06 are built and accepted; no new function is needed in any of them.
- **Change to a complete module (task IV-K5, D-031):** MOD-01's detail page and change forms move to `/incidents/{id}/manage`, its list page is replaced by this module's, its redirects point at the overview, and its temporary "Actions" link (AC-F05) is dropped. About 13 existing test lines request `/incidents/{id}` or the list page and about 30 tests in `tests/incidents/` touch MOD-01's pages, so they move to the new address in the same task; nothing else about MOD-01's behaviour changes. Approving Gate B approves this change.
- **Limits you would be accepting:** this is my own design-level review, not a formal checklist run (DEC-001); no real browser or screen-reader check will be possible from here, only structure and text; the page is a snapshot with no auto-refresh (IV-F06); the list reads incidents one by one (IV-F07, measured in IV-T22); the review and its "not done" marker come with MOD-05 (IV-F09).
Status: **approved.**
Approval line: user, 2026-12-22. This approves the Proposed Medium security/UX findings as designed in, accepts the Low findings as proposed, and approves the change to the complete MOD-01 in task IV-K5 (D-031). No question is open.
## Code review (2026-12-23)
Scope: `src/incidentflow/incident_view/`, the MOD-01 change (`incidents/web.py`: forms moved to `/manage`, list and `/` removed), the `main.py` changes (new router, the oversized-id handler) and `tests/incident_view/` against `spec.md`, `design.md`, `tasks.md`. Own review, not a formal checklist run (DEC-001). I did not change the code. Tests: 208 passed (whole suite). Besides reading the code I probed the running app: whether a transaction is already open when the page handler starts, a list of 301 incidents with 3,000 actions and how long a writer waits behind a board read, multi-line update text, a locked database during a read, oversized ids in a form, the close confirmation's Cancel link, and a GET with an expired session. While building, I broke the code in seven places: tests failed each time.

Checked and no finding: every page section, rule and error row in `spec.md` is implemented as written; the module imports no write function and has no write route; facts come only from the owning modules' read functions (the "last updated" meaning, the overdue rule and the timeline wording are not copied); output is escaped everywhere (title, service, impact, update text, names and action titles tested); the page parts agree with each other under concurrent writes (live test: on all 60 overviews the people's open counts add up to the open-actions table); the transaction is joined when one is already open and ended otherwise (probe: none is open when the handler starts); the board of 301 incidents with 3,000 actions took 0.05 s and delayed a concurrent writer by 0.01 s; the route order keeps `/incidents/new` working; unknown, non-numeric and oversized ids give the readable 404 on every page that takes an id; a locked database gives the readable 503 page; security headers apply and there is no inline script or style; the MOD-01 change moved the forms unchanged and the four edited tests only changed their address; no new dependencies and no secrets.

| ID | Where | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|---|
| IV-CR-01 | `main.py` database-busy handler | A locked database during a **read** shows "The system is busy and nothing was saved" (probe), which is wrong for a page that saves nothing | Low | Choose the wording by request type: for a read, "The system is busy. Please reload in a moment." | Accepted by the user 2026-12-23 (D-032) |
| IV-CR-02 | `ui.py` stylesheet | Line breaks in a status update are lost on the overview (and on the timeline page): the text is shown in one run | Low | One stylesheet rule that keeps line breaks (`white-space: pre-wrap`) for the update text | Accepted by the user 2026-12-23 (D-032) |
| IV-CR-03 | `incidents/web.py` close confirmation | "Cancel" returns to the overview, not to the page with the change forms where the person was working | Low | Point Cancel at `/incidents/{id}/manage` | Accepted by the user 2026-12-23 (D-032) |
| IV-CR-04 | `incident_view/web.py` links | On a closed incident, a responder still sees "Change this incident" and "Post an update", and both lead to pages saying nothing can be changed (the spec lists these links for every responder) | Low | Hide those two links on a closed incident, keep "Add or change actions"; this changes the spec line, so it needs your OK | Accepted by the user 2026-12-23 (D-032) |
| IV-CR-05 | `incident_view/web.py` template | Small repeats: the lead appears in the summary and again under "Who is doing what"; with no open actions the page says "No open actions." and then "Nothing is open." under an "Open actions" heading | Low | Remove the repeated lines | Accepted by the user 2026-12-23 (D-032) |
| IV-CR-06 | all pages | Times are shown as `2026-12-22T18:32:35.500085Z UTC` (microseconds and both Z and UTC), hard to read | Low | One display helper for all pages: `2026-12-22 18:32 UTC`; the stored value stays as it is | Accepted by the user 2026-12-23 (D-032) |
| IV-CR-07 | `spec.md` Rules, IV-S03, IV-T16 | "A GET never writes" is slightly too strong: MOD-06 removes an expired session when a page is read with it (probe: the row is gone). No incident, action or timeline data changes, and IV-T16 only compares those four tables | Low | Reword the claim to "no incident, action or timeline data is changed by a GET" and add a case with an expired session | Accepted by the user 2026-12-23 (D-032) |
| IV-CR-08 | `service.py` overview | The overview reads the whole timeline of an incident and then keeps 20 entries; a very long incident reads everything each time | Low | Accept at evaluation scale (A-09); a limit on MOD-03's `list_entries` is the later fix | Accepted by the user 2026-12-23 (D-032) |
| IV-CR-09 | `tests/incident_view/test_view_web.py` | Tidiness: IV-T08 has a vacuous `or "resolved" in page` clause, IV-T10 has leftover dead code (`... if False else ...`), IV-T17 uses `__import__("datetime")` | Low | Tidy the three tests | Accepted by the user 2026-12-23 (D-032) |
| IV-CR-10 | `main.py` oversized-id handler | The handler answers any `OverflowError` with a 404, which could hide a real overflow bug elsewhere | Low | Accept; such errors would show up in tests as a 404 where a value was expected | Accepted by the user 2026-12-23 (D-032) |

### Result
No Critical, High or Medium findings; ten Low findings (IV-CR-01 to IV-CR-10), all accepted as they are by the user on 2026-12-23 (D-032). Gate C is not requested yet.
## Gate C request (2026-12-23)
Evidence: a fresh run gives **208 passed, 0 failed** for the whole suite (38 new for this module). All eight tasks IV-K1 to IV-K8 are Done. The code review found no Critical, High or Medium finding; the ten Low findings were accepted as they are on 2026-12-23 (D-032). Gate B decisions D-031 are built in, including the change to the complete MOD-01 (forms moved to `/incidents/{id}/manage`, list and `/` redirect moved to this module, temporary "Actions" link dropped) and the fix for oversized ids on every page that takes an id.
Limits you would be accepting:
- No real browser or screen-reader check (structure and text only).
- The ten accepted Low findings (IV-CR-01 to IV-CR-10): among them a locked-database read saying "nothing was saved", line breaks lost in updates, Cancel on the close confirmation going to the overview, change links shown on a closed incident, and times shown with microseconds.
- The page is a snapshot with no auto-refresh (IV-F06); the board reads incidents one by one and the overview reads the whole timeline to show 20 entries (IV-F07, IV-CR-08), fine at evaluation scale (measured: 301 incidents with 3,000 actions in 0.05 s).
- Times are UTC and labelled, which differs from ARCHITECTURE's "viewer's local time" (D-031).
- The review and its "not done" marker come with MOD-05 (IV-F09).
- Own review, not a formal checklist run (DEC-001).
Status: **awaiting your acceptance.**
Gate C accepted by the user in chat, 2026-12-23. Module complete. Accepted limits and open items are those listed in the Gate C request above.
