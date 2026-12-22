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
