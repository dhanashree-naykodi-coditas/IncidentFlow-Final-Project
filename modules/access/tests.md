# access: Tests
Owner of: scenarios and (later) results. Status: Approved (Gate B, 2026-12-22). No tests are run before Gate B. Test passwords are generated at test time and never written into documents.

| ID | Scenario | Expected | Covers |
|---|---|---|---|
| AX-T01 | Valid sign-in | Session starts; current_person returns the person | R01 |
| AX-T02 | Wrong password; unknown name | Same generic message in both cases | R01, R08 |
| AX-T03 | Sign in again with an old session id present | New session id; old id no longer works | design (fixation) |
| AX-T04 | Non-responder attempts a change in any module | Rejected on the server; nothing saved | R02 |
| AX-T05 | Responder deactivated mid-session | Next request is rejected and the session ends | spec rules |
| AX-T06 | Form submits a different person id as actor | Ignored; actor is the session person | R03 |
| AX-T07 | Inspect stored data | Only salted hashes; no plain passwords, none in logs | R05 |
| AX-T08 | State-changing request without or with a wrong token | Rejected; nothing saved | R06 |
| AX-T09 | Session older than 12 hours | Sign-in required | spec rules |
| AX-T10 | 5 failed sign-ins in 10 minutes | Further attempts for that name wait 5 minutes | spec rules |
| AX-T11 | Password shorter than 10 characters set by the administrator script | Rejected | spec rules |
| AX-T12 | list_people | Active people only | R07 |
| AX-T13 | Sign-in page by keyboard only | Fully usable; fields labelled | R08 |
| AX-T14 | Open every read page without signing in; then attempt any write without signing in | Reads work; writes rejected | R04, D-024 |
| AX-T15 | Sign-in requested over plain HTTP on a non-localhost host; same on localhost | Refused; allowed | D-023, AX-S05 |

Results (2026-12-22, `pytest tests`): **27 passed, 0 failed** after the code-review fixes (CR-03 added 3 tests in `test_failure_table.py`; the list below counts the 24 before CR-03 (earlier run: 17 passed; the 7 added tests are CR-01 concurrency x2, CR-04, CR-06 x2, CR-07, CR-08). Earlier run: 17 passed, 0 failed (AX-T01..T15 plus two extra checks: cookie flags/sign-out and markup escaping). Limits of AX-T07 and AX-T13: see `implementation-notes.md` IN-06. A first run of AX-T10 failed because of a mistake in the test itself (not the code); it was corrected and re-run.
