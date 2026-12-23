# review: Design
Owner of: how MOD-05 is built. Status: Approved (Gate B, 2026-12-23). Stack DEC-016, store DEC-010, event recording DEC-011, access DEC-012 and D-024. The patterns from the reviews of MOD-01, MOD-03, MOD-02 and MOD-04 are reused from the start.

## Structure
| Part | Responsibility |
|---|---|
| Domain | Field list and labels, the length and blank rules, the "may be written now" rule from the incident status, the plain-text export formatter (a pure function of already-read data); no I/O |
| Repository | The only code that touches the `review` table; never commits |
| Service | save, complete, reopen (one transaction each, `db.transaction`) and the read functions `get_review`, `state`, `export_text` (one read transaction) |
| Web layer | The review page, the save and reopen routes, the export route |

## Data (Review table)
incident_id (integer primary key, foreign key to Incident, one per incident), summary, impact, root_cause, went_well, went_badly (text, default empty), status (draft or complete, constrained), version (integer, starts at 1), created_by, created_at, updated_by, updated_at (UTC), completed_by and completed_at (nullable). No delete operation.

## Key decisions
- **Version check.** A save carries the version the form was loaded with; the update is conditional (`WHERE incident_id = ? AND version = ?`) and checked by row count inside the write-locked transaction, the same technique as the claims in MOD-01 and MOD-02. A refused save returns who saved last and when.
- **One form, two buttons.** "Save draft" and "Save and mark complete" post to the same route; completion repeats the blank checks on the server.
- **Review events.** `review_completed` and `review_reopened` are written with `timeline.record` inside the same transaction (D-033). They are two new types in MOD-03's list; the one-time rebuild of an older database built for MOD-02 already adds new types (TL-N10, AN-06), and MOD-03's wording function gets two sentences.
- **Follow-ups are read, not stored.** The review page and the export list the incident's actions through MOD-02's `list_for_incident`; creating one is the existing MOD-02 form, linked from the page (D-033).
- **Export built from read models.** The service reads the incident (MOD-01 repository `get`), the timeline (MOD-03 `list_entries` and `describe`), the review and the actions inside one read transaction, then formats. Free text is indented line by line.
- **Export is never HTML.** Content type `text/plain; charset=utf-8`; the global `nosniff` header applies; the download file name uses only the incident id.
- **Status gate** reads the incident's status through MOD-01's repository (the pattern accepted in D-028 and AC-F07).
- **No inline script or style.** Plain HTML with one external script, the shared remaining-characters counter (RV-CR-04); the stylesheet gets one rule that keeps line breaks in shown review text (the lesson of IV-CR-02).

## Interfaces
- Provides: the pages and routes above; `save_review`, `complete_review`, `reopen_review`, `get_review`, `state_of`, `export_text`.
- Requires: MOD-01 repository `get`; MOD-02 `list_for_incident` and the overdue rule; MOD-03 `record`, `list_entries`, `describe`; MOD-06 `responder_dep`, `csrf_dep`, `get_service`.
- Changes to complete modules (approved at Gate B): MOD-03, two event types and two sentences of wording (D-033); MOD-04, a Review row and an Export link on the overview; MOD-06, the four new text field names added to the list of fields an error page gives back (`DRAFT_FIELDS`) and their labels in `ui.py`; MOD-04's template and tests, one more row.
- Schema initialisation order in `main.py`: access, incidents, timeline, actions, review.

## Review findings incorporated (approved at Gate B)
| Finding | Design response |
|---|---|
| XC-03, XC-04, XC-06 | Actor from the session; every write route has `responder_dep` and `csrf_dep` |
| XC-05 | All output escaped on pages; the export is plain text |
| XC-07 | The form shows the "do not paste secrets or personal data" hint |
| XC-11 | Five labelled fields, state in words, keyboard use, descriptive link text |
| XC-13 | An ended session gives the sign-in link and keeps the typed text (field names added to `DRAFT_FIELDS`) |
| XC-14 | No inline script or style |
| XC-15 | Busy database, bad ids and conflicts use the shared readable pages |
| RV-F05 | Version check on every save |
| RV-S01 | Indented free text in the export |
| IV-CR-02 | Line breaks kept when review text is shown |
| XC-12 | Laptop width only (D-026) |
