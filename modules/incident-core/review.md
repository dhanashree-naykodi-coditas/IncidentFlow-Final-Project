# incident-core: Review
Status: **Gate B approved by the user, 2026-12-22.** External checklists do not exist here (DEC-001); the reviews below are my own reading of the documents, not a formal checklist run. Severity: Critical blocks Gate B.

## Reviews done
| Review | Result |
|---|---|
| Requirements gap check (REQ-001..003, 009, 012, 013; BR-001..004, 006; EC-001..004, 006, 008) | Each maps to a module requirement and at least one test (see tables in `requirements.md`, `tests.md`) |
| Spec/design consistency | No contradictions found |

## Reviews not yet run
None: security/privacy and UX reviews done, see the last sections.

## Findings
| ID | Finding | Severity | Status |
|---|---|---|---|
| IC-F01 | MOD-03 `record` contract is not written, so MOD-01's event behaviour cannot be fully verified | High (not Critical: blocks IC-K4, not the spec) | Closed: contract accepted D-021 |
| IC-F02 | Unspecified: initial status, backward status moves, reopen of closed, lead reassignment rules | Medium | Closed: answered D-020 |
| IC-F03 | EC-005 (duplicates) has no behaviour here beyond "no merge"; manual note is a MOD-03 update | Low | Noted |
| IC-F04 | Severity criteria are placeholders | Low | Open, OQ-08 |

## Gate B
Not requested. Open Critical findings: none. Approval line (user, date) is added here only when the user approves.

## Security/privacy and UX reviews (2026-12-22; design-level, no code exists)
Method: my own walk-through of the specs and designs of MOD-01 and MOD-03 against the decisions DEC-009..016. The standard checklists and dependency check do not exist or do not apply yet (DEC-001, no code). Findings are **Proposed** until the user agrees. Shared (cross-cutting) findings are owned here and referenced by ID from `modules/timeline/review.md`.

### Data inventory
| Data | Where | Who sees it |
|---|---|---|
| Person name, responder flag, credentials | Access layer (DEC-012) | Names: all org members; credentials: nobody (hashed) |
| Incident title, service, impact, update text (free text, may hold sensitive details) | Incident and TimelineEvent tables | All org members (BR-006) |
| Actor and times | TimelineEvent | All org members |
No financial or government identifiers are expected.

### Shared findings
| ID | Area | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|---|
| XC-01 | Security | No module or document owns the access layer (accounts, password storage, sessions). MOD-01 and MOD-03 both depend on it (DEC-012) | **High** | Specify it before Gate B, either as a new module through a G3 change or as a project-level section; user decides (OQ-18) | Owner decided: MOD-06 (D-022); its spec is still to be drafted |
| XC-02 | Security | Read access unclear: must organisation members log in to read, or is reading open on the network? BR-006 and DEC-012 are ambiguous | Medium | Answer in OQ-18 | Closed: reading is open (D-024); residual risk AX-S08 accepted |
| XC-03 | Security | Actor must come from the authenticated session, never from the form or request | Medium | Add to both designs; test it | Approved (Gate B) |
| XC-04 | Security | State-changing forms in server-rendered pages need request-forgery (CSRF) protection | Medium | Add to both designs; test it | Approved (Gate B) |
| XC-05 | Security | Free text (title, service, impact, updates) is shown to other users: stored script injection unless output is escaped | Medium | Escape all output by default; add a test with markup input | Approved (Gate B) |
| XC-06 | Security | Responder-only writes must be enforced on the server, not by hiding buttons | Medium | Already in specs and IC-T11/TL-T09; state it in both designs | Approved (Gate B) |
| XC-07 | Privacy | Updates may contain sensitive text; no filtering | Low | Show a short "do not paste secrets or personal data" hint; no filtering in baseline | Accepted (Gate B) |
| XC-08 | Security | Append-only timeline is enforced in code, not by the database | Low | Accept at evaluation scale; optional database guard later | Accepted (Gate B) |
| XC-09 | Security | No rate limiting or abuse controls | Low | Accept (single org, evaluation scale, A-09) | Accepted (Gate B) |
| XC-10 | Privacy | Person names are kept indefinitely; no removal process (DEC-015) | Low | Accept; revisit if a compliance regime appears | Accepted (Gate B) |
| XC-11 | UX/accessibility | No accessibility requirement exists in any spec | Medium | Baseline: all controls keyboard-usable, form fields labelled, severity and status never shown by colour alone. No compliance claim | Approved (Gate B) |
| XC-12 | UX | Users' devices, network and time of use are unknown (on-call responders may use phones at night) | Medium | Answer in OQ-19; until then design pages to be usable on a narrow screen | Closed: laptop only (D-026) |

### MOD-01 UX findings
| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| IC-U01 | Declaration happens under pressure | Medium | One short form: title and severity required, rest optional (matches spec); no silent default severity; show the placeholder severity criteria (OQ-08) | Approved (Gate B) |
| IC-U02 | Invalid status moves would only fail after submit | Medium | Offer only the valid next statuses for the current status | Approved (Gate B) |
| IC-U03 | Closed is terminal (D-020) and cannot be undone | Medium | Ask for confirmation before closing | Approved (Gate B) |
| IC-U04 | Another responder may change the incident while someone has the page open (EC-001) | Medium | Show the conflict result clearly (who now owns it); show last-changed time on the page | Approved (Gate B) |

### Result
No Critical findings. One High (XC-01) must be resolved or explicitly accepted by the user before Gate B.

## Gate B request (2026-12-22)
**Approved by the user in chat, 2026-12-22.** State at approval:
- Documents: all seven present; spec, design, tests and tasks updated for the accepted answers (D-020, D-021) and for the review findings (design section "Review findings incorporated", tests IC-T14..T18, task IC-K8).
- Dependencies: MOD-06 `access` is built and accepted (Gate C); the MOD-03 `record` contract is accepted (D-021) but MOD-03 itself has no Gate B yet, so IC-K4 cannot be built before MOD-03 is.
- Findings: no Critical or High open. IC-F01, IC-F02 closed; IC-F03 noted; IC-F04 (placeholder severity criteria, OQ-08) open and accepted as a placeholder per G2. Medium shared findings XC-03..XC-06, XC-11 and UX findings IC-U01..IC-U04 are Proposed and now designed in; approving Gate B approves them. XC-07..XC-10 (Low) are proposed to be accepted as they are.
- OQ-19 answered by you: laptop only (D-026). No open question remains for this gate.
Approval line: user, 2026-12-22. This also approves the Proposed Medium/UX findings (XC-03..XC-06, XC-11, IC-U01..IC-U04) as designed in, and accepts XC-07..XC-10 and IC-F04 as they are.

## Code review (2026-12-22)
Scope: `src/incidentflow/incidents/`, `ui.py`, `main.py`, `db.py` (transaction helper) and `tests/incidents/` against `spec.md`, `design.md`, `tasks.md`. Own review, not a formal checklist run (DEC-001). I did not change the code. Tests: 96 passed (whole suite). Besides reading the code I probed the running app (closed-incident edits, anonymous writes, response headers, a database held locked for 8 s, a bad id) and mutation-tested in a temporary copy: removing the write lock (`BEGIN IMMEDIATE` to `BEGIN`) made both concurrency tests and the live-server test fail, so those tests do guard it. Earlier in the build, breaking CSRF on a route, the first-claim-wins rule and the closed-incident rule also made tests fail.

Checked and no finding: every operation and every status transition matches `spec.md`; all SQL is parameterised; the actor always comes from the session; every write route has `responder_dep` and `csrf_dep`; all output is escaped (tested with markup in every field); each change and its timeline event commit or roll back together; no secrets in code or tests (test passwords are generated at run time); no new dependencies beyond the pinned set.

| ID | Where | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|---|
| IC-CR-01 | `service.py:55-120` (change_severity, edit_details, claim_lead, reassign_lead) | **A closed incident can still be changed.** Probe: after closing, severity change, lead claim and details edit all returned success and wrote timeline entries. The spec makes only status terminal; D-020 and BR-004 describe closed as the finished record. This is OQ-23, now confirmed in behaviour | Medium | Reject all four operations on a closed incident with "this incident is closed" (small change in the service plus 4 tests), or accept as is | Fixed 2026-12-22 (you chose to fix; D-027) |
| XC-13 | `access/web.py` csrf_dep (line 66), `ui.py:48` | **An ended session gives a misleading error.** Sessions last 12 hours (D-023) and incidents can run longer. A responder whose session ended sees "missing or invalid request token" with no sign-in link, and the typed text is lost. The token check runs before the sign-in check, so the real cause is hidden. Probe: anonymous write gave 403 with that message and no link | Medium | Check the session first and say "your session ended, sign in" with a link; keep the typed text for update and declare forms. Touches the accepted MOD-06 code, so needs your OK | Fixed 2026-12-22 (touches accepted MOD-06 code, see access IN-13) |
| XC-14 | `main.py`, `ui.py` | No browser security headers: only `Cache-Control` is sent (probe). Escaping is the main defence and is tested, so this is defence in depth only | Low | Add a small middleware: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin`, and a Content-Security-Policy (the one inline script on the timeline page would need a nonce or to move to a file) | Fixed 2026-12-22 |
| XC-15 | `db.py:9`, `main.py:25` | Errors outside the planned ones show badly. With the database locked by another writer for longer than the 5 s default wait, the write returned a bare "Internal Server Error" (probe: 500 after 5.7 s) and the typed text is lost. A non-numeric incident id returns raw JSON (422) | Low | Set an explicit busy timeout; handle `sqlite3.OperationalError` and validation errors with a readable page ("busy, try again", text kept) | Fixed 2026-12-22 |
| IC-CR-02 | `incidents/web.py` write routes | No feedback after a successful write: the page just reloads. A severity change to the same value (a no-op) looks identical to a real change | Low | Show a one-line result ("Severity changed" or "No change") after the redirect | Fixed 2026-12-22 |
| IC-CR-03 | `incidents/web.py:22,52`, `timeline/web.py:17` | Two similar labels mean different things: "Last changed" (any field change, not updates) on incident pages and "Last updated" (latest posted update, D-021) on the timeline page. Under pressure these can be confused | Low | Rename to, for example, "Fields last changed" and "Last status update" | Fixed 2026-12-22 |
| IC-CR-04 | `incidents/web.py` (new-incident form), `spec` IC-U01 | IC-U01 says to show the placeholder severity criteria, but no criteria text exists anywhere (OQ-08 deferred). The page only says definitions are placeholders. I cannot invent them (CLAUDE.md rule 7) | Low | Needs your text, or accept as is until the client supplies definitions (IC-F04) | Accepted by user 2026-12-22 (D-028): placeholder wording until the client supplies criteria (OQ-08, IC-F04) |
| IC-CR-05 | `repository.py:83` | The field whitelist in `update` uses `assert`, which Python removes under `-O`. Keys come from code, never from users, so it is not exploitable today | Low | Replace with an explicit check that raises | Fixed 2026-12-22 |
| IC-CR-06 | `tests/incidents/test_incidents.py` IC-T12 | The rollback test covers declare, severity, status and claim but not edit_details or reassign_lead | Low | Add the two cases | Fixed 2026-12-22 |
| IC-CR-07 | `incidents/web.py:94` | `_detail` has two unused parameters (`error`, `status_code`) | Low | Remove | Fixed 2026-12-22 |

### Result
No Critical or High findings. Two Medium findings (IC-CR-01 needs your decision, XC-13 needs a fix) and seven Low. Gate C is not requested.
### Fixes after the code review (2026-12-22)
You asked for the Medium and Low findings to be fixed. Fixed: IC-CR-01, XC-13, XC-14, XC-15, IC-CR-02, IC-CR-03, IC-CR-05, IC-CR-06, IC-CR-07 (and TL-CR-01, TL-CR-02, TL-CR-04, see [timeline/review.md](../timeline/review.md)). New tests are in `tests/incidents/test_review_fixes.py` (20 cases); I broke the code in five places in a temporary copy (closed rule, session-first check, security headers, details values, busy-error page) and the tests failed each time. Whole suite: 116 passed.
Not fixed, by design: IC-CR-04 (needs your severity wording, I will not invent it), TL-CR-03 (needs your acceptance of the deviation), TL-CR-06 (proposed accept), TL-CR-05 (MOD-02's job).
No Critical or High findings; no Medium finding is open. Gate C is not requested.
## Gate C request (2026-12-22)
**Awaiting your acceptance.** Evidence, from a fresh run just before this request:
- Tests: `pytest tests` gives 116 passed, 0 failed (access 27, incident-core and timeline 62 including a live-server concurrency test, plus the review-fix tests).
- Tasks: all done in `tasks.md`.
- Findings: no Critical, High or Medium finding is open. Fixed after the code review: IC-CR-01, XC-13, XC-14, XC-15, IC-CR-02, IC-CR-03, IC-CR-05, IC-CR-06, IC-CR-07. Accepted by you (D-028): IC-CR-04, TL-CR-03, TL-CR-06. TL-CR-05 is deferred to MOD-02 (its job). Decisions D-027 (closed incidents read-only) and D-028 are recorded.
- Limits you would be accepting: no real browser or screen-reader check (structure and text only); IC-T10 "open actions stay open" can only be proven once MOD-02 exists; a long timeline is shown in full (no paging, A-09); the event-type list needs a schema change when MOD-02 adds types (TL-N02); my own review, not a formal checklist run (DEC-001).
- Cross-module: this request covers MOD-01 `incident-core` and MOD-03 `timeline` together because they share code and tests; each is accepted separately in its own review file.
Gate C accepted by the user in chat, 2026-12-22. Module complete. Accepted limits and open items are those listed in the Gate C request above; TL-CR-05 stays with MOD-02.
