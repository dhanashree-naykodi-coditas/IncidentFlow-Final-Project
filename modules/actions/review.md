# actions: Review
Status: **Gate B approved by the user, 2026-12-22.** External checklists do not exist here (DEC-001); this is my own design-level reading, not a formal checklist run. Findings are Proposed until you agree. Critical findings block Gate B.

## Reviews done
| Review | Result |
|---|---|
| Requirements gap check (REQ-003 action part, 006, 007, 009 action events; BR-003, 004, 006; EC-001, 002, 006) | Each maps to a module requirement and at least one test. REQ-006 "with one owner" and BR-003 "exactly one owner" conflict with EC-001 (two people claiming): AC-F01 |
| Consistency with MOD-01 and MOD-03 specs | Event names `action_created`, `action_owner_changed`, `action_status_changed` match the MOD-03 spec (TL-F03 accepted); edits need one more type: AC-F02. MOD-01's "closed incident cannot change" rule (D-027) does not apply to actions, by REQ-007: stated in the spec |
| Security/privacy (design level) | Section below |
| UX and accessibility (design level) | Section below |

## Findings
| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| AC-F01 | The approved baseline words ownership two ways: BR-003 "exactly one owner, who self-assigns", REQ-006 "with one owner", and EC-001 "two responders claim the same action at once", which only happens when an action can exist unowned | Medium | OQ-24: allow "nobody yet", creator is the default owner; reading BR-003 as "never more than one owner" | Closed: recommended answer accepted by you (D-029) |
| AC-F02 | Correcting a title or due date, and reopening a done action, need an event for the timeline. The approved event list (MOD-03 spec) has no edit type. Adding one changes a complete module and its stored type check (TL-N02) | Medium | OQ-25: add `action_details_changed` to MOD-03 (task AC-K1); reopening uses the existing `action_status_changed` | Closed: recommended answer accepted by you (D-029) |
| AC-F03 | REQ-007 says actions stay open and can be completed after close, but not whether new follow-up actions can be created then. MOD-05's review lists follow-up actions, which suggests yes | Medium | OQ-26: allow it | Closed: recommended answer accepted by you (D-029) |
| AC-F04 | Due date meaning: a plain calendar date; "today" is the UTC date, so for people across time zones "overdue" may differ by hours | Low | Accept for the baseline; note in the spec | Approved (Gate B) |
| AC-F05 | Reaching the actions page needs a link on the incident page, which is MOD-01 (complete). MOD-04 will replace it | Low | One-line link now, recorded as a change to MOD-01's notes | Approved (Gate B) |
| AC-F06 | The action text field ("title", at most 200 characters) is my inference from D-015 and the MOD-03 payload list | Low | Recorded as assumption A-10 | Accepted (Gate B); assumption A-10 |
| AC-F07 | MOD-02 would read MOD-01's repository to check an incident exists, the same pattern you accepted for MOD-03 (D-028) | Low | Repeat the pattern | Approved (Gate B) |
| AC-F08 | An action owned by a person who is later deactivated stays theirs and is shown by name; EC-002 lets any responder reassign | Low | Accept; no automatic release | Approved (Gate B) |
| AC-F09 | No paging or deletion; a very long action list is shown whole (A-09, DEC-015) | Low | Accept for the baseline | Approved (Gate B) |

## Security/privacy review (design level)
Method and the shared findings XC-01..XC-15 are owned by `modules/incident-core/review.md`; they apply here and are not copied.

Data inventory: action titles (free text, may hold sensitive details), owner names, due dates, timeline entries about them. All readable by anyone who can reach the app (D-024), writable by responders only. No financial or government identifiers expected.

| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| AC-S01 | A form field names the new owner; a forged id could set a deactivated person, a non-responder or a missing person as owner | Medium | Validate on the server: person exists, is active and is a responder (test AC-T10) | Approved (Gate B) |
| AC-S02 | Action pages use the action id alone; an action must be loaded with its incident check and the responder check on every write route | Low | Every write route loads the action first, 404 if missing; guards as in XC-03/04/06 | Approved (Gate B) |
| AC-S03 | Action titles may contain secrets or personal data; no filtering | Low | Show the "do not paste secrets or personal data" hint (as XC-07) | Approved (Gate B) |

## UX and accessibility review (design level)
| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| AC-U01 | "Overdue" must not depend on colour | Medium | Show the word "Overdue" next to the date (test AC-T22) | Approved (Gate B) |
| AC-U02 | A second person claiming an owned action sees only a failure | Medium | Show who owns it and how to ask for reassignment (as IC-U04; test AC-T23) | Approved (Gate B) |
| AC-U03 | A table of identical "Mark done" buttons is ambiguous for screen-reader and keyboard users | Low | Each button's accessible name includes the action's title | Approved (Gate B) |
| AC-U04 | Done actions would crowd the list during an incident | Low | Open actions first, earliest due date first; done after | Approved (Gate B) |
| AC-U05 | After closing an incident, people may assume actions are closed too | Low | The actions page says "Incident is closed. Actions stay open as follow-ups." (the MOD-01 close page already says so) | Approved (Gate B) |

## Result
No Critical or High findings. The three Medium questions were answered by you as D-029 (OQ-24, OQ-25, OQ-26). Medium security and UX findings (AC-S01, AC-U01, AC-U02) are designed in. Low findings are proposed to be accepted as they are when you approve Gate B.

## Gate B request (2026-12-22)
**Approved by the user in chat, 2026-12-22.** State at approval:
- Documents: all seven present (`plan`, `requirements`, `spec`, `design`, `tests`, `tasks`, `review`), written to the approved baseline and your answers D-029.
- Questions: none open. OQ-24, OQ-25, OQ-26 answered (D-029); assumption A-10 (action title, at most 200 characters) is recorded as Assumed.
- Findings: no Critical or High. AC-F01 to AC-F03 closed. Proposed and designed in if you approve: Medium AC-S01, AC-U01, AC-U02. Proposed to be accepted as they are: Low AC-F04 to AC-F09, AC-S02, AC-S03, AC-U03 to AC-U05.
- Dependencies: MOD-01, MOD-03 and MOD-06 are built and accepted. One change to a complete module is part of this work: task AC-K1 adds the event type `action_details_changed` (and the due date in the `action_created` payload) to MOD-03, including how an existing database gets the new type (TL-N02). A one-line link on the incident page also touches MOD-01 (AC-F05).
- Limits: my own design-level review, not a formal checklist run (DEC-001); no code exists yet.
Approving also approves the proposals listed above, the MOD-03 change in AC-K1 and the AC-F07 repository-read pattern (as accepted for MOD-03 in D-028). The approval line (user, date) is added here only when you approve.
Approval line: **Gate B approved by the user in chat, 2026-12-22.** This also approves the Proposed Medium findings AC-S01, AC-U01, AC-U02 as designed in, accepts the Low findings AC-F04 to AC-F09, AC-S02, AC-S03 and AC-U03 to AC-U05 as they are, approves the MOD-03 change in task AC-K1, and accepts the AC-F07 repository-read pattern.
## Code review (2026-12-22)
Scope: `src/incidentflow/actions/`, the MOD-03 change (`timeline/repository.py` migration, `timeline/service.py` wording), `ui.py` message keys, the incident-page link, and `tests/actions/`, `tests/timeline/test_migration.py` against `spec.md`, `design.md`, `tasks.md`. Own review, not a formal checklist run (DEC-001). I did not change the code. Tests: 170 passed (whole suite). Besides reading the code I probed the running app and database (invalid edits of a missing action, a bad date stored in the database, two processes rebuilding an older database at the same moment, a session ending during an edit, quote characters in a title, an unknown owner value) and, while building, broke the code in five places (claim rule, owner check, closed-incident rule, migration, overdue rule): the tests failed each time.

Checked and no finding: every operation, rule and error row in `spec.md` is implemented as written (owner at most one, first claim wins, any responder reassigns to an active responder or releases, done and reopen, edits, closed incidents never limit actions, list order, overdue rule); all SQL is parameterised; the actor always comes from the session; every write route has `responder_dep` and `csrf_dep`; titles and names are escaped, including quote characters inside attributes (probe: no breakout); each change and its timeline event commit or roll back together; the migration keeps every entry (ids, times, actors, payloads), keeps the table append-only, leaves the database unchanged when it fails, and eight trials of two simultaneous starts all ended correctly (a second start waits for the first, then finds nothing left to do or repeats harmlessly); no new dependencies; no secrets in code or tests.

| ID | Where | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|---|
| AC-CR-01 | `web.py` details route (reads the action again inside its error handler) | **A bad edit of a missing action crashes.** Probe: saving a blank title or a bad date for action 99 returned a bare "Internal Server Error" instead of "action not found". The spec says an unknown action is rejected as not found. Only reachable by typing the address by hand (actions are never deleted) | Low | Look the action up before validating, or catch the not-found in the handler; add a test | Accepted by the user 2026-12-22 (D-030) |
| AC-CR-02 | `domain.py` `is_overdue`, `repository.py` schema | A due date that is not a real date, if one ever reached the database (direct edit, bad import), makes both the incident's actions page and that action's page fail with a 500 (probe). Nothing in the app can write one | Low | Add a format check to the table, and treat an unreadable date as "not overdue" on display | Accepted by the user 2026-12-22 (D-030) |
| AC-CR-03 | `access/web.py` `DRAFT_FIELDS` | When a session ends or the database is busy during a create or edit, the title is given back but the typed due date is lost (probe) | Low | Add `due_date` to the kept fields and give it a label on the error page | Accepted by the user 2026-12-22 (D-030) |
| AC-CR-04 | `web.py` create route | Any owner value other than "nobody" silently means "me" (probe: "weird-value" made the creator the owner) | Low | Accept only "me" and "nobody"; otherwise show an error | Accepted by the user 2026-12-22 (D-030) |
| AC-CR-05 | `service.py` `reassign_action` | The new owner is checked before the transaction starts; if that person is deactivated in between, the old state is used. The window is tiny | Low | Do the check inside the transaction | Accepted by the user 2026-12-22 (D-030) |
| AC-CR-06 | `actions/service.py:27`, `incidents/service.py:22` | The responder check is copied in two services (the timeline has it inline) | Low | One shared helper in the access module | Accepted by the user 2026-12-22 (D-030) |
| AC-CR-07 | `tests/actions` | `spec.md` Concurrency says two simultaneous changes to one action both apply and each event records the values it replaced; only claims are tested with threads (MOD-01 has the equivalent test IC-T13) | Low | Add a threaded test for two reassigns and two status changes | Accepted by the user 2026-12-22 (D-030) |
| AC-CR-08 | `tests.md`, `tasks.md` (AC-K1), `timeline/tests.md` | The notes say TL-T03 now also covers `action_details_changed`, but no timeline test records that type directly; it is covered through AC-T12 and the migration test | Low | Add the type to the TL-T03 test, or reword the notes | Accepted by the user 2026-12-22 (D-030) |

### Result
No Critical, High or Medium findings; eight Low findings (AC-CR-01 to AC-CR-08), all accepted as they are by the user on 2026-12-22 (D-030). Gate C is not requested yet.
## Gate C request (2026-12-22)
Evidence: a fresh run gives **170 passed, 0 failed** for the whole suite (54 new tests). All ten tasks AC-K1 to AC-K10 are Done. The code review found no Critical, High or Medium finding; the eight Low findings were accepted as they are on 2026-12-22 (D-030). Gate B decisions D-029 are built in, including the MOD-03 change (new event type, one-time rebuild of an older database, readable action wording; TL-CR-05 fixed) and the link on the incident page (AC-F05).
Limits you would be accepting:
- No real browser or screen-reader check (structure and text only); the date field relies on the browser's date picker.
- The eight accepted Low findings (AC-CR-01 to AC-CR-08): among them a server error page when a bad edit targets a missing action, a due date lost when a session ends mid-edit, an unknown owner value on the create form meaning "me", and only claims tested with real threads.
- The upgrade rebuilds the timeline table once at the first start; copy the database file first (implementation-notes AN-06).
- Adding another timeline event type later needs the same kind of schema change (TL-N02).
- Own review, not a formal checklist run (DEC-001).
- MOD-04 `incident-view` and MOD-05 `review` are not documented or built; they will read actions through `get_action`, `list_for_incident` and `open_for_incident`.
Status: **awaiting your acceptance.**
Gate C accepted by the user in chat, 2026-12-22. Module complete. Accepted limits and open items are those listed in the Gate C request above.
