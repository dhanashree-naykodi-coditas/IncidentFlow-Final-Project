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
