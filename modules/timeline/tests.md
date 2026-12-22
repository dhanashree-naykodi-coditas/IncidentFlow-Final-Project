# timeline: Tests
Owner of: scenarios and (later) results. Status: Approved (Gate B, 2026-12-22). No tests are run before implementation.

| ID | Scenario | Expected | Covers |
|---|---|---|---|
| TL-T01 | Responder posts an update | Entry with system time, actor, text | R01 |
| TL-T02 | Blank text; text of 2001 characters | Rejected, nothing saved | R01 |
| TL-T03 | `record` called with a valid type for an existing incident | Entry saved; id returned | R02 |
| TL-T04 | `record` with unknown type, unknown incident, missing actor | Rejected, nothing saved | R02 |
| TL-T05 | Caller's transaction rolls back after `record` | No entry remains | R02, DEC-011 |
| TL-T06 | Any attempt to edit or delete an entry | No such operation exists; table has no update/delete path | R03 |
| TL-T07 | Two updates at the same instant | Both kept; order by time then id | R04, EC-007 |
| TL-T08 | last_updated with updates; with none | Latest update time; declaration time | R05 |
| TL-T09 | Non-responder posts; non-responder lists | Post rejected; list works | R06 |
| TL-T10 | Post on a closed incident | Rejected with reason | OQ-17 |
| TL-T11 | Duplicate-suspect note posted as an update | Stored as an ordinary update | R07, EC-005 |
| TL-T12 | List for an incident with MOD-01 and MOD-02 events | All shown in time order | R02 |

Results: none yet.

Added after the security/UX review (proposed with the design update):
| ID | Scenario | Expected | Covers |
|---|---|---|---|
| TL-T13 | Form submits another person as author | Ignored; the signed-in person is the actor | TL-S01, XC-03 |
| TL-T14 | Update posted without or with a wrong token | Rejected, nothing saved | XC-04 |
| TL-T15 | Update text containing markup | Shown as text, not run | XC-05 |
| TL-T16 | Open an update page for a closed incident | No form; the reason is shown | TL-U01 |
| TL-T17 | Timeline page read without signing in | Works (D-024) | XC-06 |

Results (2026-12-22, `pytest tests`): **all pass.** TL-T01..T12 are in `tests/timeline/test_timeline.py`, TL-T13..T17 plus form behaviour in `tests/timeline/test_timeline_web.py`. TL-T06 is enforced by database triggers as well as by the absence of edit/delete code. `tests/test_live_concurrency.py` runs six responders against a real server (declare, claim lead, change severity, 30 updates): no server errors, exactly one lead claim won, all 30 updates kept in time order. Whole suite: 96 passed.
Tests added after the code review (2026-12-22): details entries show old and new values (long values shortened); counter has a single screen-reader region; a missing incident has its own exception. See `tests/incidents/test_review_fixes.py`. Whole suite: 116 passed.
Change for MOD-02 (D-029, 2026-12-22): TL-T03 now also covers the type `action_details_changed`; `tests/timeline/test_migration.py` covers rebuilding an older database and the readable action wording. Whole suite: 170 passed.
