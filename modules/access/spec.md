# access: Specification
Owner of: behaviour of MOD-06. Status: Proposed (module Gate B pending). Points formerly marked OQ-21 were accepted by the user 2026-12-22 (D-023).Reading without sign-in was accepted by the user 2026-12-22 (D-024).

## Person
id, display name (unique), is_responder (true/false), active (true/false), password hash. Credentials never appear in documents, logs or pages.

## Operations
| Operation | Who | Rules |
|---|---|---|
| sign_in | anyone | Name and password; on success a new session starts and any earlier session id is discarded; on failure one generic message ("name or password is wrong") |
| sign_out | signed-in person | Ends the session |
| current_person | other modules | Returns the person of the session, or none |
| require_responder | other modules | Returns the person if signed in, active and flagged responder; otherwise rejects the change |
| list_people | signed-in person | Active people, for owner and lead choices; readers who are not signed in only see names already shown on incidents |
| issue_token / check_token | other modules | Request-forgery token tied to the session (issued only to signed-in people); a state-changing request without a valid token is rejected |
| create_person, set_responder, deactivate, reset_password | administrator, outside the web app | Done by a command-line/seed step, no self-registration |

## Rules
- An inactive person cannot sign in and their session ends at next request.
- Session ends after 12 hours or on sign-out.
- Password: at least 10 characters.
- After 5 failed sign-ins for a name in 10 minutes, further attempts for that name wait 5 minutes.
- Reading needs no sign-in (D-024): every read page works for anyone who can reach the app. Every write needs a signed-in, active responder.

## Errors
| Case | Behaviour |
|---|---|
| Wrong name or password | Generic message; no hint which |
| Not signed in / not a responder / inactive | Change rejected with the reason; nothing saved |
| Missing or invalid token | Rejected; nothing saved |
| Session expired | Asked to sign in again; typed text is not lost where practical |
