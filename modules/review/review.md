# review: Review
Status: **Gate B approved by the user, 2026-12-23.** External checklists do not exist here (DEC-001); this is my own design-level reading, not a formal checklist run. Findings are Proposed until you agree. Critical findings block Gate B.

## Reviews done
| Review | Result |
|---|---|
| Requirements gap check (REQ-010, REQ-011; BR-005; EC-008; D-016) | Each maps to a module requirement and at least one test. Four wording gaps: RV-F01 to RV-F04 |
| Consistency with MOD-01, 02, 03, 04 and 06 | Every read goes through an existing read function; follow-ups stay with MOD-02 (one owner per fact). Three small changes to complete modules are needed (MOD-03 types, MOD-04 overview, MOD-06 draft-field list): RV-F03, RV-F09, RV-F10 |
| Security/privacy (design level) | Section below |
| UX and accessibility (design level) | Section below |

## Findings
| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| RV-F01 | REQ-010 says "after an incident, responders can complete" a review, but not from which status. D-027 makes a closed incident read-only for MOD-01, which must not stop the review, because reviews normally follow the close | Medium | OQ-31: a review can be saved once the incident is resolved or closed, and stays editable after close | Closed: recommended answer accepted by you (D-033) |
| RV-F02 | EC-008 says an unfinished review is shown as "not done" but nothing says what makes one done: all five fields, some of them, or an explicit act | Medium | OQ-32: an explicit "mark complete" that needs summary and root cause; the other fields stay optional; a complete review can be reopened | Closed: recommended answer accepted by you (D-033) |
| RV-F03 | REQ-009 lists the events that reach the timeline (declaration, severity, updates, action changes, resolution); the review is not named. Without events, finishing or reopening a review leaves no trace in the audit trail. Adding events changes the complete MOD-03 | Medium | OQ-33: record two events, `review_completed` and `review_reopened`; ordinary saves are not recorded (the review shows who saved last and when) | Closed: recommended answer accepted by you (D-033) |
| RV-F04 | The architecture says follow-ups are Actions, but an action has no marker that makes it a follow-up of the review; REQ-007 only says actions may stay open after close | Medium | OQ-34: the review page and export list all of the incident's actions and call the open ones follow-ups still to do; no new marker on actions | Closed: recommended answer accepted by you (D-033) |
| RV-F05 | Two responders editing the same free-text review would silently overwrite each other (lost update) | Medium | Version number checked on every save; the refused person sees who saved and when and keeps their text (design, tests RV-T11, T12, T29) | Approved (Gate B) |
| RV-F06 | The size limit of 5,000 characters per field and the five-field layout are my inference from D-016 and the architecture's Review entity | Low | Recorded as assumption A-11 (limit only); the fields come from REQ-010 | Approved (Gate B) |
| RV-F07 | Text edits of a review are not kept as history; only the last saver and the completion and reopening events are recorded | Low | Accept for the baseline (DEC-015 keeps the timeline as the audit trail); recording every save is possible later | Approved (Gate B) |
| RV-F08 | BR-005 (blameless) cannot be enforced by software; names also appear in the timeline as actors | Low | Hint on the form only; stated in the requirement | Approved (Gate B) |
| RV-F09 | The overview of MOD-04 must show the review state (EC-008) and link to the export: one row and one link in a complete module's template | Low | Approve with Gate B as task RV-K6 | Approved (Gate B) |
| RV-F10 | An error page gives back typed text only for the field names in `DRAFT_FIELDS` (MOD-06): the four new field names must be added | Low | One-line change and labels, task RV-K6 | Approved (Gate B) |
| RV-F11 | The export is a snapshot and can be out of date minutes later | Low | The first line says when it was made and that later changes are not included | Approved (Gate B) |
| RV-F12 | An incident reopened after a complete review leaves the review complete while the situation changed | Low | Keep the review as written and say so on the page (RV-T19); no automatic change | Approved (Gate B) |
| RV-F13 | There is no list of closed incidents that still lack a review (EC-008 is shown per incident only) | Low | Out of scope for the baseline; MOD-04's list could show it later | Approved (Gate B) |

## Security/privacy review (design level)
Method and the shared findings XC-01..XC-15 are owned by `modules/incident-core/review.md`; they apply here and are not copied.

Data inventory: review text (five free-text fields that may hold sensitive details about causes and customers), who saved and completed it, and the timeline and action data already readable. All readable by anyone who can reach the app (D-024), writable by responders only. The export copies all of it into a file that leaves the app.

| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| RV-S01 | In a plain-text export, a line inside someone's text could look like a heading or a timeline entry and mislead the reader (forged structure) | Medium | Indent every line of free text; test RV-T22 | Approved (Gate B) |
| RV-S02 | Review text is shown to many people: script injection if output is not escaped (XC-05) | Medium | Escape all output on pages; no `safe` filter; test RV-T17 | Approved (Gate B) |
| RV-S03 | The export must never be treated as a web page by the browser, and the download file name must not carry user text | Medium | `text/plain; charset=utf-8`, global `nosniff`, name `incident-<id>.txt`; test RV-T23 | Approved (Gate B) |
| RV-S04 | Actor, token and responder checks on every write; the version and the status gate are checked on the server, never trusted from the form | Medium | `responder_dep`, `csrf_dep`, actor from the session, version and status read inside the transaction (XC-03, 04, 06) | Approved (Gate B) |
| RV-S05 | Review text may contain secrets or personal data; the export spreads it | Low | The "do not paste secrets or personal data" hint (XC-07); no filtering; responsibility stays with the writer | Approved (Gate B) |
| RV-S06 | Very large form bodies | Low | The 5,000-character limit is enforced on the server for every field | Approved (Gate B) |
| RV-S07 | Bad or oversized ids in the page and export addresses | Low | The shared readable 404 (IVN-06); test RV-T24 | Approved (Gate B) |

## UX and accessibility review (design level)
| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| RV-U01 | Five long text fields are hard to fill from a blank box, and a placeholder disappears when typing | Medium | A visible label on each field plus one guiding question under it (for example "What happened and how was it resolved?"); never placeholder-only (XC-11) | Approved (Gate B) |
| RV-U02 | "Not done" must not rely on colour or a bare word | Medium | The state in words ("not started", "in progress", "complete") on the review page and the overview | Approved (Gate B) |
| RV-U03 | Losing typed text after a conflict or an ended session is the worst outcome for a long review | Low | Conflict and ended-session pages give the text back (RV-T12, T16) | Approved (Gate B) |
| RV-U04 | The two buttons must say what they do | Low | "Save draft" and "Save and mark complete" | Approved (Gate B) |
| RV-U05 | "Copy as text" needs the text on screen and a download | Low | The export opens as plain text in the browser (select and copy) and has a Download link | Approved (Gate B) |
| RV-U06 | A reader or a person on an unfinished incident must see why there is no form | Low | A sentence: sign in as a responder, or wait until the incident is resolved | Approved (Gate B) |
| RV-U07 | Line breaks in review text must show | Low | The stylesheet rule that keeps line breaks (IV-CR-02) | Approved (Gate B) |
| RV-U08 | Laptop width only (D-026) | Low | No narrow-screen layout | Approved (Gate B) |

## Result
No Critical or High finding. The four Medium findings RV-F01 to RV-F04 are closed by your answers (D-033); the other Medium findings are designed in. No question is open; Gate B can be requested.
## Gate B request (2026-12-23)
State for your decision:
- **Documents:** all seven are present (`plan`, `requirements`, `spec`, `design`, `tests`, `tasks`, `review`), written to the approved baseline (REQ-010, REQ-011, BR-005, EC-008, D-016) and your answers D-033. Nine requirements, 29 test scenarios (RV-T01 to T29), 8 tasks (RV-K1 to K8).
- **Questions:** none open. OQ-31 to OQ-34 are answered (D-033). Assumption A-11 (5,000 characters per field) is recorded as Assumed.
- **Findings:** no Critical or High. RV-F01 to RV-F04 (Medium) are closed by D-033. The other Medium findings RV-F05, RV-S01 to RV-S04, RV-U01 and RV-U02 are designed in. Approving Gate B approves these as designed in and accepts the Low findings as proposed: RV-F06 to RV-F13, RV-S05 to RV-S07, RV-U03 to RV-U08.
- **Dependencies:** MOD-01, MOD-02, MOD-03, MOD-04 and MOD-06 are built and accepted; the reads use existing functions.
- **Changes to complete modules (task RV-K1 and RV-K6), approved by Gate B:**
  - MOD-03: two new event types `review_completed` and `review_reopened` with two sentences of wording. An existing database is brought up to date by the one-time rebuild already built for MOD-02 (copy the database file first).
  - MOD-04: a "Review" row (state in words, with a link) and an "Export as text" link on the overview, with its template and tests.
  - MOD-06: the review field names (`summary`, `root_cause`, `went_well`, `went_badly`; `impact` is already there) added to `DRAFT_FIELDS` in `access/web.py`, with labels in `ui.py`, so an error page gives typed review text back.
- **Limits you would be accepting:** this is my own design-level review, not a formal checklist run (DEC-001); no real browser or screen-reader check will be possible from here, only structure and text; review text edits are not kept as history, only the last saver and the completion and reopening events (RV-F07); blameless wording cannot be enforced by software (RV-F08); the export is a snapshot (RV-F11); there is no list of incidents that still lack a review (RV-F13).
Status: **approved.**
Approval line: user, 2026-12-23. This approves the Proposed Medium findings as designed in, accepts the Low findings as proposed, and approves the three changes to complete modules: MOD-03 (two event types, RV-K1), MOD-04 (Review row and export link, RV-K6) and MOD-06 (`DRAFT_FIELDS` and labels, RV-K6). No question is open.
## Code review (2026-12-23)
Own walk-through of the code against `spec.md`, `design.md` and `tests.md` (no external checklists, DEC-001). Review only: no code was changed. 258 tests pass. Probes ran against a temporary database through the real app.

**Checked and found consistent with the spec**
- Every rule in the spec is implemented: status gate, blank and length checks, completion needs summary and root cause, reopen, "no change", complete-review lock, conflict page with who and when.
- Writes: actor from the session only, `responder_dep` and `csrf_dep` on both write routes, version compared inside the write-locked transaction and again in the conditional update; mutation checks (RVN-11) confirm each layer is tested.
- All stored text is escaped on pages; the export is `text/plain`, `nosniff`, with a download name built from the integer id only.
- Timeline failure rolls back the whole save, completion and reopen.
- Reading the review page, the export and the overview writes nothing. Export of an incident with 2,000 timeline entries took 0.14 s (109 KiB).
- Huge, negative or non-numeric ids and versions give readable 404, 409 or 400 pages, never a server error.
- The three changes to complete modules match what Gate B approved; MOD-04's tests pass unchanged.

| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| RV-CR-01 | Control characters pass into the export. A review field, an update or an action title containing an escape sequence (probe: `ESC[2J`, `ESC[31m`, BEL) is written into the plain-text export unchanged, as are bidi override characters (U+202E) and line-separator characters (U+2028). Someone who prints the downloaded file in a terminal, or pastes it there, gets the screen cleared or recoloured; a bidi override can reverse text visually. NUL bytes are also accepted and stored in review fields. Pages are not affected (browsers show them as text). Only the export spreads the text outside the app | Medium | In the export formatter, replace control characters other than newline and tab, bidi controls and U+2028/U+2029 with a visible marker such as `?`; reject NUL and other control characters in the five review fields on save (400, text kept). Add tests for both. Updates (MOD-03) and action titles accept such characters at input already; the export formatter covers them without changing those modules | Fixed 2026-12-23 (you asked for all six to be fixed; tests RV-T30..T34) |
| RV-CR-02 | A draft review on an incident that was reopened (investigating or mitigating) shows the text read-only with no form and no sentence saying why or what to do. Probe confirmed. RV-U06 asked for the reason to be shown; the test RV-T04 covers only "no review yet" | Low | Add the sentence "The incident is open again. The review can be changed once the incident is resolved." for a draft too, and a test | Fixed 2026-12-23 (you asked for all six to be fixed; tests RV-T30..T34) |
| RV-CR-03 | The copy of the typed text that the conflict page and the ended-session page give back is cut at 5,000 raw characters, but a browser sends each line break as two characters while the server counts one. Probe: 900 lines (4,500 characters, valid) came back as 833 lines. The save itself is not affected; only the on-screen copy is short | Low | Raise `DRAFT_LIMIT` in `access/web.py` to 10,000 (one line in MOD-06), or normalise line breaks before cutting; add a test with line breaks near the limit | Fixed 2026-12-23 (you asked for all six to be fixed; tests RV-T30..T34) |
| RV-CR-04 | The five text areas stop accepting characters at 5,000 with no message (browser `maxlength`) and have no remaining-characters count, unlike the update box. The existing counter script only works for one field id | Low | Accept for the baseline, or generalise the counter script to the five fields | Fixed 2026-12-23 (you asked for all six to be fixed; tests RV-T30..T34) |
| RV-CR-05 | `web.py` reads the session cookie with the literal name `"session"` instead of the shared `COOKIE` constant. If the name ever changed, responders would silently see the read-only page | Low | Import `COOKIE` and use it | Fixed 2026-12-23 (you asked for all six to be fixed; tests RV-T30..T34) |
| RV-CR-06 | While an export or overview read is open, a save waits for it (probe: a 1.5 s read held a save for 1.4 s). Reads here are short (0.14 s for 2,000 entries), and this is the same locking accepted for MOD-04 (IV-CR-08) | Low | Accept; no change | Left as is: the review proposed no code change, and the wait comes from the database's default locking (DEC-010), not from this module. Tell me if you want a change anyway |

**Result:** no Critical or High finding. One Medium (RV-CR-01) and five Low findings. RV-CR-01 to RV-CR-05 are fixed (2026-12-23); RV-CR-06 is left as is (see its row). 271 tests pass. Gate C is not requested.
