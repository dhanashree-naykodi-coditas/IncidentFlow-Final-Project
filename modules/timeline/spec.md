# timeline: Specification
Owner of: behaviour of MOD-03 and the `record` contract. Status: Approved (Gate B, 2026-12-22). The `record` contract and the points formerly marked OQ-17 were accepted by the user 2026-12-22 (D-021).

## Entry fields
id (increasing), incident id, event type, actor (person), occurred_at (UTC, set by the system, never by the caller or browser), payload (structured old/new values, or update text).

## Event types (the set is owned here; a new type is a change to this module)
| Type | Written by | Payload |
|---|---|---|
| declared | MOD-01 | title, severity |
| severity_changed | MOD-01 | old, new |
| details_changed | MOD-01 | affected service, impact (old, new) |
| status_changed | MOD-01 | old, new (a change to resolved or closed is also a status_changed) |
| reopened | MOD-01 | old, new |
| lead_changed | MOD-01 | old, new person |
| update | MOD-03 | text |
| action_created | MOD-02 | action id, title, owner, due date |
| action_owner_changed | MOD-02 | action id, old, new owner |
| action_status_changed | MOD-02 | action id, old, new |
| action_details_changed | MOD-02 | action id, title, changes (old and new title and/or due date); added by D-029 |

## `record` contract (accepted, OQ-15)
| Item | Definition |
|---|---|
| Inputs | incident id, event type, actor, payload |
| Behaviour | Validates the type and that the incident exists; sets occurred_at; appends the entry; returns the entry id |
| Transaction | Runs inside the caller's transaction; if it fails, the caller's change is rolled back (DEC-011) |
| Direction | One-way: MOD-03 never calls MOD-01 or MOD-02 |
| Failure | Unknown type, unknown incident or missing actor: rejected, nothing written |

## Operations
| Operation | Who | Rules |
|---|---|---|
| post_update | responder | text required, non-empty, at most 2000 characters; incident must not be closed; written as an `update` entry |
| list_entries | any org member | all entries of an incident, ordered by occurred_at then id |
| last_updated | any org member | time of the latest `update` entry; if none, the declaration time |

## Rules
- Entries cannot be edited or deleted. A correction is a new update.
- Simultaneous entries are all kept (EC-007).

## Errors
| Case | Behaviour |
|---|---|
| Blank or too-long text | Rejected naming the problem; nothing saved |
| Closed incident | Rejected with the reason |
| Non-responder posts | Rejected; reading still works |
