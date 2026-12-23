# review: Tests
Owner of: scenarios and (later) results. Status: Approved (Gate B, 2026-12-23). No tests are run before implementation. Scenarios marked (OQ-n) follow your answers D-033.

| ID | Scenario | Expected | Covers |
|---|---|---|---|
| RV-T01 | Responder saves the first review of a resolved incident with some fields filled | Review created: in progress, version 1, saved by and at set; fields kept exactly (line breaks too) | R01, R06 |
| RV-T02 | First save with every field blank | Refused: nothing to save; no review row | R01 |
| RV-T03 | A field of 5,000 characters; of 5,001 | First accepted; second refused naming the field, text kept, nothing saved | R01 |
| RV-T04 | Save while the incident is investigating or mitigating; resolved; closed (OQ-31) | First two refused with the reason; the others saved, including after close (D-027 does not apply) | R01 |
| RV-T05 | Incident closed with no review at all | Close works; overview and review page say "not done: not started" (EC-008) | R02 |
| RV-T06 | State words for no review, saved draft, completed | "not started", "in progress", "complete" on the review page and the overview | R02 |
| RV-T07 | Complete with summary and root cause filled (OQ-32); with either blank | First: complete, completed by and at set, `review_completed` in the timeline. Second: refused naming what is missing, typed text kept, nothing changed | R04, R07 |
| RV-T08 | Save a complete review without reopening | Refused with the reason | R04 |
| RV-T09 | Reopen a complete review | In progress again; `review_reopened` in the timeline; editable | R04, R07 |
| RV-T10 | Save with no change; complete a complete review; reopen an in-progress review | No new version, a "no change" message; nothing recorded twice | R04 |
| RV-T11 | Two responders save from the same version at once, with real threads | Exactly one saves; the other is refused with who saved and when; version rose by one | R09 |
| RV-T12 | Second responder loads, first saves, second saves (conflict page) | 409 page names the first saver and time and gives the typed text back | R09, RV-U03 |
| RV-T13 | Timeline failure while completing and while reopening (`record` made to fail) | Full rollback: status, version and completion fields unchanged | R07 |
| RV-T14 | Non-responder and signed-out save, complete, reopen | Refused; reading works; nothing changed | R06 |
| RV-T15 | Actor of every write | The signed-in person, whatever fields the form posts; saved by, completed by and timeline actor agree | R06, XC-03 |
| RV-T16 | Every write route without or with a wrong token; with an ended session | 403; ended session gives the sign-in link and keeps all typed review text | XC-04, XC-13 |
| RV-T17 | Markup in every field, in an action title and in the incident title | Shown as text on the review page and the overview; nothing runs | RV-S02 |
| RV-T18 | Review page lists the incident's actions, open first, with owner, due date and the word "Overdue"; link to add one | Matches MOD-02's list and order; works on a closed incident (OQ-34) | R08 |
| RV-T19 | Incident reopened after a complete review | Review kept as written, still complete; page says the incident is open again and the review can be edited once resolved | R04 |
| RV-T20 | Export of an incident with review, timeline and actions | Plain text in the specified layout; timeline oldest first; open actions marked; "Exported <time> UTC" line | R05 |
| RV-T21 | Export of an incident with no review and no actions | "REVIEW (not started)" and an empty actions section; no error | R05, R02 |
| RV-T22 | Free text containing lines that look like headings or timeline lines | Every line of free text is indented in the export; no forged heading or entry | RV-S01 |
| RV-T23 | Export headers and download | `text/plain; charset=utf-8`, `nosniff`; `?download=1` gives an attachment named `incident-<id>.txt`; no HTML anywhere | RV-S03 |
| RV-T24 | Export and review page for an unknown or oversized id | Readable 404, no server error | RV-S07 |
| RV-T25 | Reading the review page and the export writes nothing | Incident, action, timeline and review tables unchanged | R05 |
| RV-T26 | Review row and export link on MOD-04's overview | State in words and the links present for everyone; no form added | RV-F09 |
| RV-T27 | New wording in the timeline for the two review events, and an older database rebuilt with the new types | Readable sentences; entries copied unchanged; append-only still holds (as TL migration tests) | R07, D-033 |
| RV-T28 | Structure: one h1, h2 per section, labelled textareas, state as words, buttons named by what they do | Present | RV-U01..U03 |
| RV-T29 | Six responders and six readers at once on a real server: saves, completes, reads and exports | No server errors; every page complete; exactly one winner per conflicting save | R09 |
| RV-T30 | A control character (escape, bell, NUL, delete, a bidi override, U+2028, a C1 character) in a review field; tab and line breaks | The first set is refused naming the field, text kept, nothing saved; tab and line breaks are kept | RV-CR-01 |
| RV-T31 | Updates and action titles containing such characters, then an export | None of them appear in the export; each is replaced by `?`; tab kept | RV-CR-01 |
| RV-T32 | Draft review, incident reopened | Read-only text and the sentence saying the incident is open again | RV-CR-02 |
| RV-T33 | 900 lines sent with browser line breaks, then a stale save | The conflict page gives back all 900 lines; the same text saves with the right version | RV-CR-03 |
| RV-T34 | Five counters and the shared script | Each field has a count and a screen-reader region; the update box counter still works | RV-CR-04 |
## Results (2026-12-23)
Whole suite: **271 passed** (208 before this module, 63 new in `tests/review/`: 50 from the build and 13 for the code-review fixes). The real-server test RV-T29 runs six responders saving from the same version at once and six readers loading the review page, the export and the overview: exactly one save wins (303), five get 409, no server error, 180 complete pages, one review row at version 1. Twelve deliberate mutations in a temporary copy were each caught (`implementation-notes.md` RVN-11).

| Scenario | Where | Result |
|---|---|---|
| RV-T01..T03, T05..T10, T13..T15, T19, T25, T27 | `test_review_service.py` | Pass |
| RV-T11 (two real threads, same version) | `test_review_service.py` | Pass |
| RV-T20..T22 (export layout, empty export, forged structure) | `test_review_service.py` | Pass |
| RV-T04, T06, T12, T14, T16..T19, T23..T26, T28 | `test_review_web.py` | Pass |
| RV-T29 | `test_live_review.py` | Pass |
| RV-T30..T34 (code-review fixes) | `test_review_service.py`, `test_review_web.py` | Pass |
| Not checked | real browser, screen reader | not possible here |
