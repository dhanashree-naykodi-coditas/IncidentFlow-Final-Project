# access: Design
Owner of: how MOD-06 is built. Status: Approved (Gate B, 2026-12-22). Stack DEC-016, store DEC-010, access decision DEC-012, hosting DEC-014.

## Structure
| Part | Responsibility |
|---|---|
| Person repository | Reads/writes the Person table; the only code touching it |
| Credential functions | Hash and verify passwords; no other code sees plain passwords |
| Session handling | Create, look up, expire and end sessions; issue and check the request-forgery token |
| Guards | `current_person` and `require_responder`, used by every module's routes and services |
| Administration script | Command-line step to create people, set the flag, deactivate, reset a password |
| Web layer | Sign-in and sign-out pages only |

## Data
Person: id, name (unique), is_responder, active, password_hash, created_at (UTC). Session: random id, person id, created_at, expires_at, token. Sessions live in the same database (DEC-010).

## Key decisions
- Passwords hashed with a salted, deliberately slow hash from a maintained library or the language's standard library; parameters set in configuration. No plain text anywhere.
- Session id is long and random, sent in a cookie marked HttpOnly and SameSite, and Secure whenever the app is served over HTTPS. A new id is issued at sign-in (no session fixation).
- The guard reads the person from the session on every request; no module accepts a person id from a form for attribution.
- Initial accounts come from a seed/example configuration file that holds no real passwords; real values are set by the administrator script and never committed.
- Transport: credentials must travel over HTTPS except on localhost; the app refuses to serve sign-in over plain HTTP on any other host (D-023, AX-S05).

## Interfaces
- Provides to MOD-01..05: `current_person`, `require_responder`, `list_people`, `issue_token`/`check_token`.
- Requires: nothing from other modules.
