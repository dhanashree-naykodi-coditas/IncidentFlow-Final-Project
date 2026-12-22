# incident-core: Implementation notes
Owner of: deviations and decisions made while building MOD-01. Code: `src/incidentflow/incidents/`, shared `db.py`, `ui.py`, `main.py`. Tests: `tests/incidents/`.

| ID | Note | Related |
|---|---|---|
| IC-N01 | Limits not in the spec were added: title 200 characters, affected service and impact 2000 each | spec Errors |
| IC-N02 | Resolved: a closed incident can no longer have severity, details or lead changed (D-027, review IC-CR-01); spec updated | spec, D-020, OQ-23 |
| IC-N03 | IC-T10 is only partly proven until MOD-02 exists (no actions yet) | REQ-013, BR-004 |
| IC-N04 | Concurrent changes use both the write lock (`BEGIN IMMEDIATE`, in `db.transaction`) and, for the lead, a conditional update, so changes run one after another and events record true old values | EC-001, IC-T13 |
| IC-N05 | The lead event stores names and ids so the timeline reads well later | REQ-009 |
| IC-N06 | Pages are basic: a declare form and a page with the change forms (the list and the combined view moved to MOD-04, IC-N15). The combined view (owner, status, timeline together) is MOD-04's job; the timeline has its own page for now | REQ-008, MOD-04 |
| IC-N07 | A global handler shows HTTP errors (for example 403 from the access guards) as a readable, escaped page instead of raw JSON | IC-U02 |
| IC-N08 | Closing needs confirmation through a second page (no script needed); a closed incident shows that its status cannot change | IC-U03 |
| IC-N09 | Layout is laptop-width, plain HTML with labels, table captions and text for severity/status (no colour-only meaning). Not checked in a real browser or with a screen reader | XC-11, D-026 |
| IC-N10 | After a change the page shows a short result ("Severity changed", "No change: ...") chosen by a fixed key in the address (`?done=`); free text can never appear there | IC-CR-02 |
| IC-N11 | Style and the one script are served from `/static/` so the Content-Security-Policy can forbid inline code; security headers are added to every response by a middleware in `main.py` | XC-14 |
| IC-N12 | Errors keep what was typed: when a write fails (session ended, bad token, busy database) the error page gives back the title, update text, service and impact in read-only boxes (escaped; never the token or a password). Busy waits are 10 s (`db.BUSY_TIMEOUT_S`), then a 503 page | XC-13, XC-15 |
| IC-N13 | Labels changed: "Fields last changed" (incident pages) and "Last status update" (timeline) | IC-CR-03 |
| IC-N14 | A one-line "Actions" link was added to the incident page for MOD-02 (AC-F05). IC-T10 is now fully covered: the action half is AC-T13 in `tests/actions/test_actions.py`, and the old table-absent check was removed | IC-N03 |
| IC-N15 | MOD-04 change (D-031, IV-K5): the detail page and change forms now live at `/incidents/{id}/manage`; the list page and `/` redirect belong to MOD-04; the temporary "Actions" link (IC-N14) was dropped; change routes redirect to MOD-04's overview with the result message. See incident-view IVN-05 | OQ-27 |
