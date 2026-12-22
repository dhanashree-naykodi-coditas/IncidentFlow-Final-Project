# incident-core: Implementation notes
Owner of: deviations and decisions made while building MOD-01. Code: `src/incidentflow/incidents/`, shared `db.py`, `ui.py`, `main.py`. Tests: `tests/incidents/`.

| ID | Note | Related |
|---|---|---|
| IC-N01 | Limits not in the spec were added: title 200 characters, affected service and impact 2000 each | spec Errors |
| IC-N02 | The spec is silent on changing severity, details or lead on a **closed** incident; the code allows it (only status is terminal). Logged as OQ-23 for your decision | spec, D-020 |
| IC-N03 | IC-T10 is only partly proven until MOD-02 exists (no actions yet) | REQ-013, BR-004 |
| IC-N04 | Concurrent changes use both the write lock (`BEGIN IMMEDIATE`, in `db.transaction`) and, for the lead, a conditional update, so changes run one after another and events record true old values | EC-001, IC-T13 |
| IC-N05 | The lead event stores names and ids so the timeline reads well later | REQ-009 |
| IC-N06 | Pages are basic: an incident list, a declare form and a detail page with the change forms. The combined view (owner, status, timeline together) is MOD-04's job; the timeline has its own page for now | REQ-008, MOD-04 |
| IC-N07 | A global handler shows HTTP errors (for example 403 from the access guards) as a readable, escaped page instead of raw JSON | IC-U02 |
| IC-N08 | Closing needs confirmation through a second page (no script needed); a closed incident shows that its status cannot change | IC-U03 |
| IC-N09 | Layout is laptop-width, plain HTML with labels, table captions and text for severity/status (no colour-only meaning). Not checked in a real browser or with a screen reader | XC-11, D-026 |
