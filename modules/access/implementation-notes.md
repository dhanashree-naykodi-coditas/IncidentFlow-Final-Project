# access: Implementation notes
Owner of: deviations and decisions made while building MOD-06. Spec/design changes are made in their own files; this file only records where the code differs from or adds to them. Code: `src/incidentflow/access/`, `src/incidentflow/db.py`, `src/incidentflow/main.py`. Tests: `tests/access/`.

## Deviations and limits (none change approved behaviour)
| ID | Note | Related |
|---|---|---|
| IN-01 | The sign-in form itself carries no request-forgery token (no session exists yet). Impact is a forged sign-in, not a forged change. Accepted | XC-04 |
| IN-02 | The HTTPS check uses the request's own scheme. Behind a TLS-terminating proxy the app would see HTTP and refuse sign-in; proxy header handling is not built and needs a decision when hosting is chosen | D-023, DEC-014 |
| IN-03 | "Keep typed text when a session expires" is not implemented (the spec said "where practical") | AX-U02 |
| IN-04 | The only sign-out button is on the `/signin` page; other pages will add it when the screens exist | access-R01 |
| IN-05 | Shared pieces created for later modules: `incidentflow/db.py` (connection, UTC helpers) and `incidentflow/main.py` (app factory) | DEC-010 |
| IN-06 | Tests AX-T13 (keyboard use) check page structure (labels, landmarks), not a real keyboard session; AX-T07 checks stored data, not log output | AX-T07, AX-T13 |
| IN-07 | The administrator script prints a generated password once to the terminal; it is never written to a file | AX-S07 |
| IN-08 | Dependencies are pinned in `requirements.txt`; a local `.venv` is used and is git-ignored | DEC-016, CR-05 |
| IN-09 | HTTP is allowed only when both the Host header and the connecting address are local (stricter than the spec wording, which named only localhost) | D-023, CR-04 |
| IN-10 | SQLite connections allow cross-thread use because each request owns its connection | CR-01 |
| IN-11 | CR-02 risk accepted (D-025): lock-out is per name only, so an outsider can repeatedly lock a known responder out for 5 minutes. Revisit if the app is exposed beyond an internal network | AX-S08, D-024 |
| IN-12 | Names are limited to 100 characters (not in the spec; added for CR-03). Longer names cannot sign in and the admin script refuses to create them | CR-03 |
| IN-13 | Changed after Gate C (user asked for the review fixes, 2026-12-22): `csrf_dep` and `responder_dep` now check the session first and raise `SignInRequired` (403, "you are not signed in, or your session has ended") before the token check, so an ended session is not reported as a bad token; a new `draft_dep` keeps typed text for the error page; HTTPException handling in `main.py` adds a sign-in link. Behaviour and status codes for allowed and rejected requests are otherwise unchanged; all 27 access tests still pass | XC-13 |
| IN-14 | MOD-05 changes (2026-12-23): `DRAFT_FIELDS` gained the review field names, and `DRAFT_LIMIT` rose from 5,000 to 10,000 characters because browsers send each line break as two characters while the review limit counts one (RV-CR-03). No other behaviour changed | RVN-05, RV-CR-03 |
