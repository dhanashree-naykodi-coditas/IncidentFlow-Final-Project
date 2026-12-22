# incident-view: Design
Owner of: how MOD-04 is built. Status: Proposed. Stack DEC-016, store DEC-010, access DEC-012 and D-024. The patterns from the MOD-01, MOD-03 and MOD-02 reviews are reused from the start.

## Structure
| Part | Responsibility |
|---|---|
| Domain | The elapsed-time wording (pure function of two times) and the "overdue count" helper; no I/O |
| Service | `overview(conn, incident_id, now)` and `board(conn, now)`: read the other modules and return plain read models; no writes, no table of its own |
| Web layer | The two pages; calls the service only; links built from the signed-in person's responder flag |

## Read models
`Overview`: incident, last-update time, elapsed words, latest update entry (or none), lead, people with open actions (name, open count, overdue count), unowned open count, open actions, done count, timeline slice (latest entries newest first), total entries. `BoardRow`: incident, last-update time and words, open count, overdue count.

## Key decisions
- **Compose, do not copy.** Every fact is read from the module that owns it at request time; nothing is stored here (one owner per fact).
- **One read transaction.** The service opens an explicit read transaction, reads everything, and ends it. In SQLite's default mode this makes all the reads agree and holds the read lock for milliseconds. Not WAL (not chosen in DEC-010).
- **Existing read functions only.** No new function is needed in MOD-01, MOD-02 or MOD-03. The board calls `last_updated` and `open_for_incident` once per incident (many small queries): fine at evaluation scale (D-012, A-09); noted as IV-F07.
- **Clock injected** (`now`), as in the other services, so elapsed words can be tested exactly.
- **Front door (OQ-27, recommended C).** MOD-04 owns `GET /incidents/{id}` and `GET /incidents`. MOD-01's change forms move unchanged to `GET /incidents/{id}/manage`; MOD-01's change routes keep their addresses and, after a change, redirect to the overview with the result message (the page already shows the fixed result messages). If you choose option A instead, the overview lives at `/incidents/{id}/overview`, the list stays MOD-01's, and nothing in MOD-01 changes except a link.
- **No script, no inline style.** Plain HTML and the existing stylesheet (XC-14).

## Interfaces
- Provides: the two pages; `overview` and `board` (read only).
- Requires: MOD-01 repository `get`, `list_all`; MOD-02 `list_for_incident`, `open_for_incident`, `domain.is_overdue`; MOD-03 `list_entries`, `last_updated`, `describe`; MOD-06 `get_service` (who is looking). It never calls a write function.
- Changes to complete modules (only if OQ-27 = C, task IV-K5): MOD-01's detail route and template move to `/incidents/{id}/manage`, its list page is replaced by this module's, the redirects after changes point to the overview, and its tests move to the new address. Also removes the temporary "Actions" link on the incident page (AC-F05), which the overview replaces.

## Review findings incorporated (proposals until Gate B is approved)
| Finding | Design response |
|---|---|
| XC-05 | All output escaped; no `|safe` anywhere in these templates |
| XC-06 | No write route here; links to forms are shown to responders, but the forms' own routes enforce the rule on the server |
| XC-11 | Headings in order, table captions, header cells with scope, status and overdue as words, keyboard-only use, descriptive link text |
| XC-12 | Laptop width only (D-026) |
| XC-14 | No inline script or style |
| XC-15 | Unknown ids and busy database use the shared readable pages |
| IV-S03 | A GET never writes; tested by comparing the database before and after |
| IV-F08 | One read transaction for a consistent page |
| IV-U02 | Section order puts status, last update and who is doing what first |
