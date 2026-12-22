# review: Requirements
Owner of: module-level refinements only. Project requirements stay in `docs/requirements/` and are referenced by ID. Status: Proposed.

| ID | Refines | Statement | Status |
|---|---|---|---|
| review-R01 | REQ-010 | A responder can write one review per incident with five text fields: summary, impact, root cause, what went well, what went badly (depends on OQ-31) | Proposed |
| review-R02 | REQ-010, EC-008 | An incident can be closed without a review; its review is shown as "not done", in words: not started, in progress or complete | Proposed |
| review-R03 | REQ-010, BR-005 | The form asks for causes and learnings, not people or fault, and has no field for naming who was at fault. The software cannot enforce this | Proposed |
| review-R04 | REQ-010, D-016 | A responder can mark the review complete and can reopen it for changes (depends on OQ-32) | Proposed |
| review-R05 | REQ-011 | Anyone who can reach the app can get the incident's timeline and review as plain text, to read and copy or to download | Proposed |
| review-R06 | REQ-014, BR-006 | Only responders write; every save, completion and reopening is attributed to the person and the time; reading needs no sign-in (D-024) | Proposed |
| review-R07 | REQ-009 | Completing and reopening a review appear in the incident's timeline (depends on OQ-33) | Proposed |
| review-R08 | REQ-010 | Follow-ups are the incident's actions (MOD-02), listed on the review page and created there by link; no copied text (depends on OQ-34) | Proposed |
| review-R09 | REQ-010 | One review per incident; two responders saving at the same time cannot silently overwrite each other | Proposed |

Gaps found while writing these were logged as OQ-31 (when a review can be written), OQ-32 (what "done" means), OQ-33 (timeline entries for reviews) and OQ-34 (what a follow-up is). The size limit of a field is assumption A-11.
