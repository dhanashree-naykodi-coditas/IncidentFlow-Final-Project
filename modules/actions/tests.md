# actions: Tests
Owner of: scenarios and (later) results. Status: Approved (Gate B, 2026-12-22). No tests are run before implementation. Scenarios marked D-029 follow your answers to OQ-24..26.

| ID | Scenario | Expected | Covers |
|---|---|---|---|
| AC-T01 | Responder creates an action with title, themselves as owner and a due date | Saved: open, owner = creator, due date kept; one `action_created` entry with title, owner, due date, actor | R01, R08 |
| AC-T02 | Create with no owner yet (D-029); with no due date | Saved with no owner / no due date; event says owner nobody | R01, R02 |
| AC-T03 | Blank or whitespace title; 201 characters; 200 characters | First two rejected naming the field, nothing saved; 200 accepted | R01 |
| AC-T04 | Due date "2026-02-30", "31/12/2026", "20261231", empty | First three rejected naming the field; empty accepted as none | R01 |
| AC-T05 | Create on an unknown incident | Rejected as not found; nothing saved | R01 |
| AC-T06 | Claim an unowned action | Owner set; `action_owner_changed` (old none, new claimant) | R03 |
| AC-T07 | Two responders claim the same action at the same time (real threads, separate connections) | Exactly one wins; the loser is told who owns it; one owner event only | R03, EC-001 |
| AC-T08 | Claim an already owned action | Rejected, current owner named, nothing changed | R03 |
| AC-T09 | Any responder reassigns to another active responder; to nobody (D-029) | Owner changed; event has old and new; unchanged owner is a no-op with no event | R04, EC-002 |
| AC-T10 | Reassign to a non-responder, a deactivated person, an unknown id | Rejected, nothing saved | R04, AC-S01 |
| AC-T11 | Mark done, then reopen (D-029); mark done twice | Status changes with an event each time; the repeat is a no-op | R05 |
| AC-T12 | Edit title; edit due date; clear due date; no change (D-029) | Saved with one `action_details_changed` event each; no change saves nothing | R09 |
| AC-T13 | Close an incident that has open actions | Actions unchanged (still open, same owners); closing succeeded without them | R06, BR-004, EC-006, completes IC-T10 |
| AC-T14 | On a closed incident: reassign, mark done, claim; create a new action (D-029) | All succeed as for an open incident | R06, R07, REQ-007 |
| AC-T15 | A reopened incident keeps its actions | Same actions and owners | R06, EC-004 |
| AC-T16 | Non-responder and signed-out person try every write; they list and read | Writes rejected, nothing saved; reads work | R10 |
| AC-T17 | The timeline write fails during create, claim, reassign, status change, edit | Whole operation rolled back: no action, owner, status or title change remains | R08, DEC-011 |
| AC-T18 | The author fields in a form try to name another actor | Ignored; the actor is the signed-in person | R10, XC-03 |
| AC-T19 | A write without the token or with a wrong token | Rejected with the reason, typed title given back | R10, XC-04, XC-13 |
| AC-T20 | Titles and names containing markup, on every page and in the timeline | Shown as text, never run | XC-05 |
| AC-T21 | List order: open with earliest due date, open with none, done | Open first by due date (none last), then done | R11 |
| AC-T22 | "Overdue" word for an open action past its date; not for done, not for no date, not for today | Word shown exactly then; page does not rely on colour | AC-U01 |
| AC-T23 | Claim conflict page | Names the current owner | AC-U02 |
| AC-T24 | Pages: security headers, no inline script or style, result messages after changes, readable errors | As for MOD-01 and MOD-03 | XC-14, XC-15 |
| AC-T25 | Whole app on a real server with six responders creating, claiming and completing actions at once | No server errors; one claim wins per action; every change has its timeline entry | R03, R08 |

Method: automated tests (pytest) at service and page level, as for MOD-01 and MOD-03; concurrency uses real threads and a live server. Results are recorded here after implementation.
Results (2026-12-22, `pytest tests`): **all pass, 170 in the whole suite.** AC-T01..T17, T21, T22 (rule) are in `tests/actions/test_actions.py` (service level; AC-T07 uses two real threads with separate connections), AC-T18..T20, T22..T24 plus the access rules, closed-incident page, button names and error pages in `tests/actions/test_actions_web.py`, AC-T25 in `tests/actions/test_live_actions.py` (six responders against a real server: no server errors, exactly one claim of 303 and five of 409, 7 created, 1 owner and 6 status entries, times in order). The MOD-03 change (AC-K1) is covered by `tests/timeline/test_migration.py`: an older database is rebuilt with every entry unchanged, stays append-only, a failed rebuild changes nothing, and action events read as sentences. AC-T13 completes the closing half of IC-T10. Checked by deliberately breaking the code in five places (conditional claim, owner check, closed-incident rule creeping in, the migration, the overdue rule): tests failed each time. Not checked: a real browser or screen reader; the date picker only by its HTML type.
