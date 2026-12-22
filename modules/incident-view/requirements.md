# incident-view: Requirements
Owner of: module-level refinements only. Project requirements stay in `docs/requirements/` and are referenced by ID. Status: Proposed.

| ID | Refines | Statement | Status |
|---|---|---|---|
| incident-view-R01 | REQ-008, D-008 | One page per incident shows its status, who is doing what, and the timeline together | Proposed |
| incident-view-R02 | REQ-005, BR-006, D-024 | Anyone who can reach the app can open that page and the incident list, read-only, without signing in | Proposed |
| incident-view-R03 | REQ-005, D-014 | The page shows when the incident was last updated, as a time and in elapsed words, and the latest status update itself. No cadence is enforced and nothing warns about silence | Proposed |
| incident-view-R04 | REQ-008, PP-01 | The page shows the lead and the people who own open actions, with how many each; open actions with no owner are named as such (depends on OQ-28) | Proposed |
| incident-view-R05 | REQ-007, EC-006 | After an incident is closed its open actions stay visible, labelled as follow-ups | Proposed |
| incident-view-R06 | REQ-005 | An incident list shows every incident with status, lead, last status update and open actions | Proposed |
| incident-view-R07 | BR-006 | The module writes nothing; responders reach the change forms of MOD-01, MOD-02 and MOD-03 through links | Proposed |
| incident-view-R08 | REQ-005 | The page states the time it was produced, so a page left open is recognised as old | Proposed |
| incident-view-R09 | EC-004 | A reopened incident shows its whole history, closure and reopening both | Proposed |

Gaps found while writing these were logged as OQ-27 (which page is the front door), OQ-28 (meaning of "owner(s)"), OQ-29 (timeline order and length) and OQ-30 (UTC or viewer's local time).
