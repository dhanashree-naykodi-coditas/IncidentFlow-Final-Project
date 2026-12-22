# incident-core: Design
Owner of: how MOD-01 is built. Status: Proposed. Stack: DEC-016 (Python, FastAPI, server-rendered pages); data store: DEC-010; event recording: DEC-011; access: DEC-012. Project data model: `docs/ARCHITECTURE.md`.

## Structure
| Part | Responsibility |
|---|---|
| Domain rules | Validation and status transitions from `spec.md`; no I/O, so it is unit-testable alone |
| Repository | Reads/writes the Incident table; the only code touching it |
| Service | One function per operation in `spec.md`; opens a transaction, applies the rule, writes the row, calls the MOD-03 `record` contract, commits |
| Web layer | Routes and pages for declare, edit, status, lead; calls the service only |

## Data (Incident table)
id (integer key), title, severity (constrained to three values), status (constrained to four values), affected_service, impact, lead_person_id (nullable), declared_by, declared_at (UTC), updated_at (UTC). Constraints enforce the allowed values; transition rules are enforced in the domain layer.

## Key decisions
- First-claim-wins on lead: a single conditional update (`set lead where lead is empty`), checking the affected row count; no application-level lock.
- Timeline event is written in the same transaction as the change, so neither can exist without the other (DEC-011).
- Responder check uses the Person flag from the access layer (DEC-012); MOD-01 does not manage accounts.
- Time is always UTC (ARCHITECTURE.md).

## Interfaces
- Provides to MOD-02..05: read an incident by id; check an incident exists and its status.
- Requires from MOD-03: `record` contract (D-021).
- Requires from access layer: current person and responder flag.
