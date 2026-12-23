# review: Specification
Owner of: behaviour of MOD-05. Status: Approved (Gate B, 2026-12-23). The points formerly marked OQ-31 to OQ-34 were answered by you on 2026-12-23 (D-033).

## The review
One per incident. Five text fields: summary, impact, root cause, what went well, what went badly. Each may be empty while the review is in progress and holds at most 5,000 characters (assumption A-11). Follow-ups are not a field: they are the incident's actions (D-033).
Stored with it: a version number, who saved it last and when, who completed it and when.

## States (shown in words)
| State | Meaning |
|---|---|
| not started | No review has been saved. This and "in progress" are what EC-008 calls "not done" |
| in progress | Saved at least once, not marked complete |
| complete | A responder marked it complete (D-033) |

## Operations
| Operation | Who | Rules |
|---|---|---|
| view | any org member | Shows the state, the fields, who saved last and when, and the follow-up actions. Works on any incident, in any status |
| save | responder | Allowed only while the incident is resolved or closed (D-033). First save creates the review and must contain some text; later saves must carry the version the person started from, otherwise they are refused (conflict). A complete review cannot be saved until it is reopened. No change: no new version and no message of success |
| complete | responder | Done from the same form as a save ("Save and mark complete"). Needs summary and root cause to be non-blank (D-033). Saves, marks complete, records `review_completed` (D-033) |
| reopen | responder | Complete becomes in progress; records `review_reopened`. Allowed while the incident is resolved or closed |
| export | any org member | Plain-text snapshot of the incident, its timeline, its review and its actions (format below) |

## Export format (plain text, times UTC)
```
INCIDENT <id>: <title>
Exported <time> UTC. A snapshot: later changes are not included.

SUMMARY
Status, severity, lead, affected service, impact, declared by and at

TIMELINE (oldest first; times UTC)
<time>  <person>  <event type>
    <what happened, MOD-03 wording; every line of text indented>

REVIEW (<not started | in progress | complete>)
Summary / Impact / Root cause / What went well / What went badly, each with its text
Last saved by <person> at <time>. Completed by <person> at <time>.

ACTIONS (open ones are follow-ups still to do)
[open] <title>, owner <person or nobody yet>, due <date or none> (overdue where it applies)
[done] <title>, ...
```
Free text (titles, updates, review fields) is written with every line indented, so a line in someone's text can never look like a heading or a timeline line. The export route is `GET /incidents/{id}/export.txt`; with `?download=1` the browser saves it as `incident-<id>.txt`.

## Rules
- The incident's own status never blocks reading, the export or the actions (D-027 stops changes to the incident, not to the review).
- If an incident is reopened after its review was completed, the review is kept as written and its state stays complete; the page says the incident is open again and that the review can be edited once it is resolved.
- Blameless (BR-005): the form says to describe causes and learnings, not people; nothing checks the text.
- The actor of every change is the signed-in person, never a form field.
- All stored text is shown as text on pages, never as markup.
- Control characters (other than line break and tab), line and paragraph separators and bidirectional override characters are refused in the five fields (400, text kept) and shown as `?` in the export, whatever module wrote them (RV-CR-01).
- Each field shows how many characters are left (RV-CR-04); a draft on an incident that is open again says why it cannot be changed (RV-CR-02).

## Pages
- `GET /incidents/{id}/review`: state, form (for responders, when allowed), follow-up actions with a link to add one, "Export as text" and "Download" links.
- `POST /incidents/{id}/review` (save, or "Save and mark complete"), `POST /incidents/{id}/review/reopen`.
- `GET /incidents/{id}/export.txt`.
- Change to MOD-04's overview (task RV-K6): a "Review" row in the summary with the state in words and a link, and an "Export as text" link.

## Errors
| Case | Behaviour |
|---|---|
| Unknown or oversized incident id | Readable "not found" page, 404 |
| Incident not resolved or closed | Save refused with the reason; nothing saved |
| First save with every field blank | Refused: nothing to save |
| Field over 5,000 characters | Refused naming the field; text kept |
| Control characters in a field | Refused naming the field; text kept |
| Complete without summary or root cause | Refused naming what is missing; text kept |
| Version out of date (someone saved first) | Refused (409) saying who saved and when; the typed text is kept on the page |
| Complete review saved without reopening | Refused with the reason |
| Non-responder or signed-out write | Refused; reading still works |
| Timeline failure while completing or reopening | Everything rolled back |
