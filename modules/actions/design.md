# actions: Design
Owner of: how MOD-02 is built. Status: Approved (Gate B, 2026-12-22). Stack DEC-016, store DEC-010, event recording DEC-011, access DEC-012. The patterns below are the ones MOD-01 and MOD-03 ended up with after their code reviews; this module reuses them from the start.

## Structure
| Part | Responsibility |
|---|---|
| Domain | Title and due-date validation, "overdue" rule; no I/O |
| Repository | The only code that touches the `action` table; never commits (the service owns the transaction) |
| Service | The operations in `spec.md`; each change and its timeline event run in one transaction (`db.transaction`, which takes the write lock first) |
| Read functions | `get_action`, `list_for_incident`, `open_for_incident`, used by MOD-04 and MOD-05; read only |
| Web layer | Pages and forms; calls the service and read functions only |

## Data (Action table)
id (integer, autoincrement), incident_id (foreign key to Incident), title, status (open or done, constrained), owner_person_id (nullable, foreign key to Person), due_date (nullable text, YYYY-MM-DD), created_by, created_at (UTC), updated_at (UTC). Index on (incident_id, status). No delete operation.

## Key decisions
- One conditional update decides a claim (`owner_person_id IS NULL`), checked by row count, inside the write-locked transaction (same technique as the lead claim in MOD-01).
- Actions do not look at the incident's status at all; the only incident check is that it exists (REQ-007). This is deliberately different from MOD-01 and MOD-03, which refuse changes on a closed incident (D-027).
- New owners are checked on the server: the person must exist, be active and be a responder; ids from forms are never trusted.
- The timeline entry is written by calling `timeline.record` inside the same transaction. Event payloads carry names and ids (as MOD-01's lead events do) so the timeline reads well later.
- Due date is validated as a real calendar date in the form YYYY-MM-DD (the browser date picker sends it); stored as text; compared with today's UTC date for "overdue".

## Interfaces
- Provides: `create_action`, `claim_action`, `reassign_action`, `set_status`, `edit_action`, `get_action`, `list_for_incident`, `open_for_incident`.
- Requires: MOD-03 `record` (built); MOD-01 to check an incident exists, through its repository's `exists` (the pattern accepted for MOD-03 in D-028; flagged AC-F07); MOD-06 `responder_dep`, `csrf_dep`, `current_person_dep`, `list_active` for owner choices.
- Needs from MOD-03 (a change to a complete module, D-029): the new event type `action_details_changed`, and the due date in the `action_created` payload.
- Pages (laptop width only, D-026): the actions list of an incident, `GET /incidents/{id}/actions`, with a create form; one page per action, `GET /actions/{id}`, with reassign and edit forms. A link to the actions list is added to the incident page (a one-line change to a complete MOD-01 page, AC-F05) until MOD-04 provides the combined view.

## Review findings incorporated (proposals until Gate B is approved)
| Finding | Design response |
|---|---|
| XC-03 | The actor of every change is the signed-in person (MOD-06); no form field names an actor |
| XC-04 | Every state-changing route uses `csrf_dep`; every form carries the token |
| XC-05 | All titles, names and messages are escaped on output; no raw HTML |
| XC-06 | Every write route uses `responder_dep`, checked on the server; reading needs no sign-in (D-024) |
| XC-07 | The create and edit forms show the "do not paste secrets or personal data" hint |
| XC-11 | Controls keyboard-usable and labelled; status and "overdue" shown as words, never colour alone |
| XC-13 | An ended session gets the sign-in page link and the typed title back (the draft field list already includes `title`) |
| XC-14 | No inline script or style; any script is served from `/static/` |
| XC-15 | Busy database and bad ids use the shared readable error pages |
| IC-CR-02 pattern | After each change the page shows a short result message from the shared fixed list (new keys for actions are added to it) |
| AC-S01 | Owner changes are validated on the server (see above) |
| AC-U01..U04 | "Overdue" word; claim conflict names the owner; buttons carry the action's title in their accessible name; open actions listed first |
| XC-12 | Laptop only (D-026) |
