# review: Plan
Module: MOD-05 (approved G3). Status: **Proposed** (drafted 2026-12-23; open questions answered, D-033; Gate B requested, awaiting approval). Structure follows CLAUDE.md; FDE workspace templates do not exist (DEC-001).

## Purpose
The short blameless post-incident review and the text export of an incident (REQ-010, REQ-011, D-016, BR-005, EC-008). A responder writes five text fields about an incident that has ended; the follow-ups are the incident's actions (MOD-02), not copied text; anyone can read the timeline and the review as plain text.

## Dependencies
- Needs MOD-01 (the incident and its status), MOD-02 (actions, read only), MOD-03 (timeline, read and `record`) and MOD-06 (who is writing) (`DEPENDENCIES.md`). All four are built and accepted, as is MOD-04, so nothing here waits on another module.
- Is not needed by any other module. It adds a review row and an export link to MOD-04's overview (a change to a complete module, task RV-K6).
- Stack and store: DEC-016, DEC-010. Access: DEC-012, D-024 (reading needs no sign-in).

## Out of scope
Review templates, versions and edit history of the text, PDF or HTML export, sending the export anywhere (DEC-013), reminders about missing reviews, a list of incidents without a review (EC-008 is shown per incident), review meetings, fault tagging.

## Steps and status
| Step | File | Status |
|---|---|---|
| Requirements | `requirements.md` | Drafted |
| Specification | `spec.md` | Drafted; OQ-31..OQ-34 answered (D-033) |
| Design | `design.md` | Drafted |
| Tests | `tests.md` | Drafted |
| Tasks | `tasks.md` | Drafted |
| Review | `review.md` | Design-level self-review, security/privacy and UX done (own review, DEC-001) |
| Gate B | `review.md` | Requested 2026-12-23; awaiting your approval |

## Risks
- Four wording gaps in the baseline were answered by D-033: when a review can be written, what "done" means, whether the review shows in the timeline (a change to the complete MOD-03) and what a follow-up is.
- Two responders editing the same free-text review can overwrite each other; designed against with a version check (RV-F05).
- A text export carries free text from many people; multi-line text must not be able to fake the export's own structure (RV-S01).
