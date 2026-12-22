# Edge Cases
Owner of: `EC-NNN`. Raised by analysis (not stated by the client); handling approved by the user 2026-12-22 (OQ-10). Related REQ/BR by ID.

| ID | Situation | Related | Proposed handling | Status |
|---|---|---|---|---|
| EC-001 | Two responders claim the same action or lead role at once | BR-003 | First claim wins; second sees who owns it and may request reassignment | Approved |
| EC-002 | An action's owner is unavailable | BR-003 | Any responder can reassign; reassignment is timeline-recorded | Approved |
| EC-003 | Severity changes during the incident | BR-002 | Allowed; old and new values are timeline-recorded | Approved |
| EC-004 | Incident is resolved prematurely and recurs | REQ-012 | Resolved incident can be reopened; timeline keeps both | Approved |
| EC-005 | Duplicate incidents declared for the same problem | REQ-001 | Out of baseline; manual note only. Merge deferred | Approved |
| EC-006 | Incident closed with open actions | BR-004 | Allowed; actions stay visible as follow-ups | Approved |
| EC-007 | Two responders post updates simultaneously | REQ-004 | Both kept, ordered by time; no overwrite | Approved |
| EC-008 | Review never completed | REQ-010 | Incident remains closable; review shown as "not done" | Approved |
