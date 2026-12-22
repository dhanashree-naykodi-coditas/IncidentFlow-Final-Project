# actions: Requirements
Owner of: module-level refinements only. Project requirements stay in `docs/requirements/` and are referenced by ID. Status: Proposed. Rows marked with an OQ depend on a question that is not answered yet.

| ID | Refines | Statement | Depends on | Status |
|---|---|---|---|---|
| actions-R01 | REQ-006 | A responder can create an action on an incident with a short title, a status (starting open) and an optional due date | A-10 | Proposed |
| actions-R02 | REQ-006, BR-003 | An action has at most one owner at any time; whether it can exist before anyone owns it is OQ-24 | OQ-24 | Proposed |
| actions-R03 | REQ-003, D-010, EC-001 | A responder can claim an unowned action for themselves; if two claim at once the first wins and the second sees who owns it | OQ-24 | Proposed |
| actions-R04 | EC-002, BR-003 | Any responder can reassign an action to another active responder (an unavailable owner does not block it) | | Proposed |
| actions-R05 | REQ-006 | A responder can mark an action done; whether it can be reopened is OQ-25 | OQ-25 | Proposed |
| actions-R06 | REQ-007, BR-004, EC-006 | Actions are independent of the incident's status: closing an incident never closes or changes its actions, and open actions can still be reassigned and completed afterwards | | Proposed |
| actions-R07 | REQ-007 | Whether new actions can be created on a closed incident (follow-ups) is OQ-26 | OQ-26 | Proposed |
| actions-R08 | REQ-009 | Every creation, owner change and status change is recorded in the timeline in the same transaction, attributed to the person who did it | | Proposed |
| actions-R09 | REQ-006 | Title and due date can be corrected after creation (OQ-25) | OQ-25 | Proposed |
| actions-R10 | BR-006, REQ-014 | Only responders create or change actions; everyone in the organisation can read them; every change is attributed to the signed-in person | | Proposed |
| actions-R11 | REQ-008, REQ-010 | The module offers read functions for the combined view (MOD-04) and the review (MOD-05): all actions of an incident, and the open ones | | Proposed |

Gaps: OQ-24, OQ-25, OQ-26 (see `docs/OPEN_QUESTIONS.md`); A-10 (action text) in `docs/discovery/assumptions.md`.
