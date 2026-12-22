# access: Review
Status: **Gate B approved by the user, 2026-12-22.** External checklists do not exist here (DEC-001); this is my own design-level walk-through, not a formal checklist run. Findings are Proposed until the user agrees. Shared findings XC-01..XC-12 are owned in `modules/incident-core/review.md`.

## Reviews done
| Review | Result |
|---|---|
| Requirements gap check (REQ-014, BR-006, DEC-012) | Each maps to a module requirement and at least one test; REQ-014 is Approved |
| Security/privacy walk-through | See findings |
| UX/accessibility walk-through | See findings |

## Findings
| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| AX-S01 | XC-01 (no owner for access) | High | Closed by creating this module | Closed |
| AX-S02 | Passwords must not be stored or logged in the clear | Medium | Salted slow hash; test AX-T07 | Proposed (in design) |
| AX-S03 | Repeated guesses at a password | Medium | Throttle after 5 failures (accepted, D-023) | Proposed (in spec) |
| AX-S04 | Session fixation and cookie exposure | Medium | New id at sign-in; HttpOnly, SameSite, Secure over HTTPS | Proposed (in design) |
| AX-S05 | If the app is served over plain HTTP on a network, passwords and session cookies are readable by others on it. DEC-014 allows an internal host without TLS | **High** | Require HTTPS except on localhost, or the user explicitly accepts the risk for evaluation use | Closed: HTTPS required (D-023) |
| AX-S06 | Administrator step is outside the web app; a mistake there affects access | Low | Document the script's usage in implementation notes; accept | Proposed |
| AX-S07 | Seeded/example accounts must never ship with real or default passwords | Medium | Example file holds placeholders only; script generates passwords at set-up | Proposed (in design) |
| AX-S08 | Reading is open to anyone who can reach the app, and incident text may be sensitive (XC-07) | Medium | Accepted by user choice (D-024) for a single organisation (D-012); host the app on an internal network only; revisit if a compliance regime appears | Accepted, D-024 |
| AX-U01 | Sign-in failure messages | Low | Generic message (in spec) | Proposed |
| AX-U02 | Session expiry in the middle of writing an update loses text | Medium | Keep typed text where practical (in spec) | Proposed |
| AX-U03 | Sign-in screen accessibility | Low | Keyboard use, labelled fields (XC-11) | Proposed |

## Gate B
**Approved by the user in chat, 2026-12-22.** Open Critical findings: none. No High is open (AX-S05 closed by D-023); OQ-20 answered (D-024). No open question remains for Gate B. Medium/Low findings stay Proposed and are carried into implementation notes if approved. Approval line: user, 2026-12-22.

## Code review (2026-12-22)
Scope: `src/incidentflow/` (access, db, main) and `tests/access/` against `spec.md`, `design.md`, `tasks.md`. Own review, not a formal checklist run (DEC-001). I did not change the code. Tests: 17 passed. Besides the unit tests I ran 64 concurrent sign-ins against a real running server, which exposed CR-01.

| ID | Where | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|---|
| CR-01 | `db.py:7`, `web.py:40` (get_service) | **Sign-in fails under concurrent use.** Each request opens a SQLite connection in one worker thread and FastAPI may use it in another, which raises `sqlite3.ProgrammingError: objects created in a thread can only be used in that same thread`. In the run, 47 of 64 concurrent sign-ins timed out and the rest worked. The 17 tests missed it because the test client is single-threaded | **High** | Open the connection with `check_same_thread=False` (safe: one connection per request, never shared), and add a concurrency test that fails before the fix | Fixed 2026-12-22 |
| CR-02 | `service.py:66`, spec rule on 5 failures | Anyone who can reach the app (reading is open, D-024) can lock a known responder out by failing 5 sign-ins, and repeat every 5 minutes, including during an incident | **Medium** | Throttle per name and client address, or accept the risk; needs your decision | Accepted by the user 2026-12-22 (D-025) |
| CR-03 | `repository.py:96` | Failed attempts for any made-up name are stored and only cleared on a successful sign-in, so the table can grow without limit | Medium | Delete rows older than the window on each check; cap name length | Fixed 2026-12-22 |
| CR-04 | `web.py:67` | The HTTPS check trusts the Host header, which a client controls; a request claiming `Host: localhost` passes. It only protects honest users from typing credentials over HTTP, so impact is low | Low | Also require the connecting address to be local | Fixed 2026-12-22 |
| CR-05 | `requirements.txt` | Dependencies are unpinned, so a later install may behave differently | Low | Pin versions after the first stable run | Fixed 2026-12-22 |
| CR-06 | `tests/access/test_access.py` | Test helper repeats a `__import__` hack and leaves connections open; no test for names differing only by case | Low | Tidy; add the case test | Fixed 2026-12-22 |
| CR-07 | `admin.py:16` | Creating a duplicate name ends in a raw database error | Low | Catch it and print a clear message | Fixed 2026-12-22 |
| CR-08 | `web.py` pages | Pages that carry a token have no `Cache-Control: no-store` | Low | Add the header | Fixed 2026-12-22 |
| CR-09 | `service.py:95` | `list_people` does not check sign-in although the spec lists "signed-in person"; no route exposes it today | Low | Decide when a module uses it; D-024 makes names public anyway | Noted |

Verified without findings: spec behaviour for sign-in, sign-out, session expiry, fixation, responder check, token check, throttle timing, HTTPS rule and escaping; passwords are only stored as salted scrypt hashes; no secrets in code or docs; no unapproved dependencies (fastapi, uvicorn, jinja2, python-multipart, httpx, pytest all follow DEC-016 or the tests).

### Fixes (2026-12-22)
CR-01 fixed by opening connections with `check_same_thread=False` (one connection per request, never shared). Two new tests in `tests/access/test_concurrency.py` fail without the fix and pass with it (checked). CR-04 (peer address also checked), CR-05 (versions pinned), CR-06 (helper tidied, case tests added), CR-07 (clear message, exit code 1) and CR-08 (`Cache-Control: no-store`) fixed. While testing CR-07 a further defect surfaced in the same area: a failed insert left a transaction open and locked the database; fixed by rolling back and closing the connection. Result: 24 tests pass.

### Gate C status
No Critical or High finding is open. CR-03 fixed (rows older than the 10-minute window are deleted on every sign-in check; names over 100 characters are rejected and never stored; the admin script refuses them too; 3 new tests, 27 pass). Residual: within one 10-minute window rows still grow with the request rate, which is bounded and accepted at evaluation scale. CR-02 accepted by the user (D-025). No Medium or higher finding is open; CR-09 is noted. CR-09 is noted. Gate C is not yet requested.

## Gate C
**Requested from the user 2026-12-22; awaiting acceptance.** Evidence (re-run just before the request): `pytest tests` gives 27 passed, 0 failed. All 10 tasks Done. No Critical, High or Medium finding open; CR-01..CR-08 fixed or accepted, CR-09 noted. Known limits: `implementation-notes.md` IN-01..IN-12. Not covered: no browser/keyboard session was run (AX-T13 checks structure only); behind a TLS proxy sign-in would be refused until proxy headers are handled (IN-02). Approval line (user, date) is added only when the user accepts.
