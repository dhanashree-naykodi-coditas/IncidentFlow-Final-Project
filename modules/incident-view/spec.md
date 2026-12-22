# incident-view: Specification
Owner of: behaviour of MOD-04. Status: Proposed. Items marked (OQ-n) follow the recommended answer in `docs/OPEN_QUESTIONS.md` and change if you answer differently.

## Pages (all read-only; no sign-in needed, D-024)
### Incident overview: `GET /incidents/{id}` (OQ-27)
Sections, in this order, so the first screen answers "what is happening, who is on it, when was it last updated":
1. **Heading and "as of".** "Incident N: title". "Shown as of <time> UTC. Reload the page to see changes."
2. **Summary.** Status, severity, lead (or "nobody"), affected service and impact (or "not recorded"), declared by and at.
3. **Last status update.** The time of the last status update (UTC) and how long ago, in words, and its author and text. If there is none: "No status update yet" and the declaration time with how long ago. No colours, thresholds or warnings (D-014).
4. **Who is doing what** (OQ-28). The lead; then each person who owns open actions with the number of open actions and how many are overdue; then "Nobody yet" with the number of open actions that have no owner. If no action is open: "No open actions".
5. **Open actions** (heading "Follow-ups still open" when the incident is closed, EC-006). A table of the open actions only: title (a link to its page), owner or "nobody yet", due date, and the word "Overdue" where it applies. The number of done actions is stated, with a link to all actions.
6. **Timeline** (OQ-29). The latest 20 entries, newest first: time (UTC), type, who, what happened (MOD-03 wording). When there are more: "Showing the latest 20 of N" and a link to the full timeline. When there are none: "No entries".
7. **Links.** For everyone: "Full timeline", "All actions". For a signed-in responder: "Change this incident" (the MOD-01 forms, OQ-27), "Post an update" (MOD-03 form), "Add or change actions" (MOD-02). For anyone else: a note that signing in as a responder is needed to change anything.

### Incident list: `GET /incidents` and `/` (OQ-27)
A table of all incidents: ID, title (link), severity, status, lead, last status update (time UTC and elapsed words), open actions (number, and "N overdue" in words). Not-closed incidents first, then closed ones; within each, newest declared first (Proposed order, IV-F10). "No incidents yet." when empty. Responders also see "Declare an incident"; readers see the note that anyone can read and responders can change.

## Rules
- The module writes nothing and owns no table. A GET never changes data.
- It reads only through the other modules' read functions: MOD-01 `get` and `list_all`; MOD-02 `list_for_incident`, `open_for_incident` and the overdue rule; MOD-03 `list_entries`, `last_updated` and `describe`. The meaning of "last updated" stays with MOD-03 (D-021: the latest status update, else the declaration time); the overdue rule stays with MOD-02; the timeline wording stays with MOD-03.
- One page is built from one read of the database (one read transaction), so the summary, the actions and the timeline agree with each other.
- Elapsed words (floored): under 1 minute "less than a minute ago"; under 60 minutes "N minute(s) ago"; under 24 hours "N hour(s) ago"; otherwise "N day(s) ago". A time in the future (clock difference) reads "just now".
- Times are UTC and labelled as such (OQ-30). "Today" for overdue is the server's UTC date (as MOD-02, AC-F04).
- All stored text (titles, names, impact, update text, action titles) is shown as text, never as markup.
- Only the incident's lead and action owners are named; no other personal data is shown.

## Errors
| Case | Behaviour |
|---|---|
| Unknown or non-numeric incident id | Readable "incident not found" page, status 404 |
| Database busy or unavailable | The shared readable error page (503); nothing partial is shown |

## Not in this module
Writing, review status, export, auto-refresh, notifications, filters, search.
