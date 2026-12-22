# timeline: Design
Owner of: how MOD-03 is built. Status: Proposed. Stack DEC-016, store DEC-010, event recording DEC-011, access DEC-012. Data model: `docs/ARCHITECTURE.md` (TimelineEvent).

## Structure
| Part | Responsibility |
|---|---|
| Record function | The `record` contract in `spec.md`; the only writer of the table; takes the caller's database connection/transaction |
| Update service | `post_update`: checks responder and incident state, then calls the record function |
| Query | `list_entries`, `last_updated`; read-only |
| Web layer | Update form and timeline list; calls the service and query only |

## Data (TimelineEvent table)
id (integer, autoincrement), incident_id (foreign key to Incident), event_type (constrained to the set in `spec.md`), actor_person_id, occurred_at (UTC), payload (text; JSON for structured values). Index on (incident_id, occurred_at, id).

## Key decisions
- Append-only by design: no update or delete operation exists in code; the table is only written through `record`.
- The caller passes its transaction so the entry and the change commit together or not at all (DEC-011).
- occurred_at comes from the server clock; ordering ties break on id.
- Payload as JSON text keeps one table for every event type; validation of payload shape is per type in code.

## Interfaces
- Provides: `record`, `post_update`, `list_entries`, `last_updated`.
- Requires: MOD-01 to check an incident exists and its status; access layer for the current person and responder flag.
