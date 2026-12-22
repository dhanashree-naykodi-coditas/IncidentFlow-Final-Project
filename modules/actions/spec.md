# actions: Specification
Owner of: observable behaviour of MOD-02. Status: Proposed. Points marked **(OQ-nn)** show my proposed answer to an open question; they are not decisions until you answer.

## Action fields
id, incident id, title (required, trimmed, at most 200 characters; A-10), status (open or done), owner (a person or nobody yet, OQ-24), due date (optional calendar date, no time of day, F-04 below), created by, created at (UTC), last changed (UTC). Storage: `design.md`.

## Operations
| Operation | Who | Rules | Timeline event (via MOD-03 `record`) |
|---|---|---|---|
| create_action | responder | incident must exist; title required; owner is the creator (default) or nobody yet **(OQ-24)**; due date optional; status starts open; allowed on a closed incident **(OQ-26)** | `action_created` (action id, title, owner, due date) |
| claim_action | responder | succeeds only if the action has no owner; otherwise rejected and shows the current owner (EC-001) | `action_owner_changed` (old none, new owner) |
| reassign_action | responder | any responder may set another active responder as owner, or release it to nobody **(OQ-24)**; no-op if unchanged | `action_owner_changed` (old, new) |
| set_status | responder | open to done, and done back to open **(OQ-25)**; no-op if unchanged | `action_status_changed` (old, new) |
| edit_action | responder | change title and/or due date **(OQ-25)**; a due date can be cleared; no-op if nothing changes | `action_details_changed` (new type, needs a MOD-03 change, OQ-25) |
| get_action, list_for_incident, open_for_incident | anyone who can reach the app (D-024) | read only; list order: open actions first (earliest due date first, no due date last, then by id), done actions after | none |

All writes need a signed-in responder; the actor is always the signed-in person (REQ-014).

## Rules
- At most one owner at a time (BR-003). A new owner must be an active responder.
- The incident's status never limits what can be done with its actions, except that the incident must exist (REQ-007, BR-004, EC-006). Closing an incident leaves every action as it is.
- "Overdue" means: open, has a due date, and the due date is before today's UTC date. It is shown as text, never by colour alone (XC-11). A done action is never overdue.
- Actions are never deleted in this baseline (DEC-015); a mistaken action is marked done with an explanatory timeline update. (Deletion would need your decision.)

## Errors
| Case | Behaviour |
|---|---|
| Missing or blank title, title over 200 characters | Rejected naming the field; nothing saved |
| Due date not a real calendar date in the form YYYY-MM-DD | Rejected naming the field; nothing saved |
| Unknown incident or action | Rejected as not found |
| Claim on an owned action | Rejected, shows the current owner and a hint to ask them or another responder to reassign |
| New owner is not an active responder, or does not exist | Rejected, nothing saved |
| Non-responder or signed-out person tries to change | Rejected, nothing saved; the page says to sign in (XC-13) |
| Timeline write fails | Whole operation rolled back (DEC-011) |

## Concurrency
Two simultaneous claims: the first committed wins (EC-001). Two simultaneous changes to the same action are applied one after another in commit order and each event records the values it replaced.

## Findings carried here
F-04: the due date is a plain calendar date; "today" is the UTC date. If the team works across time zones, a due date can look overdue a few hours early or late. Proposed; accepted when you approve Gate B.
