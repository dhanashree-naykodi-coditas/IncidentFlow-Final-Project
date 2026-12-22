# timeline: Requirements
Owner of: module-level refinements only. Project requirements stay in `docs/requirements/` and are referenced by ID. Status: Approved (Gate B, 2026-12-22).

| ID | Refines | Statement | Status |
|---|---|---|---|
| timeline-R01 | REQ-004 | A responder can post a timestamped text update on an incident | Proposed |
| timeline-R02 | REQ-009 | Events from MOD-01 and MOD-02 are recorded automatically through one contract, in the caller's transaction | Proposed |
| timeline-R03 | REQ-009, BR-002 | Timeline entries are never edited or deleted; the timeline is the audit trail (DEC-015) | Proposed |
| timeline-R04 | EC-007 | Simultaneous entries are all kept, ordered by time then by id; none overwrites another | Proposed |
| timeline-R05 | REQ-005 (data side) | The module can report when an incident was last updated | Proposed |
| timeline-R06 | BR-006 | Only responders post updates; everyone in the organisation can read the timeline | Proposed |
| timeline-R07 | REQ-004, EC-005 | A manual note about a suspected duplicate is posted as an ordinary update; no merge | Proposed |

Gaps OQ-15 and OQ-17 were answered as D-021.
