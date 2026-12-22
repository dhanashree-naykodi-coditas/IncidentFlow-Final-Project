# Discovery Q&A Log
Owner of: discovery statements (`D-NNN`). Source: structured Q&A, user acting as client (DEC-007). Date: 2026-12-22. Statements are what the user selected; anything built on them is tagged `Assumed` in `assumptions.md` until G1 approval.

## Round 1
| ID | Statement (user's selection) | Question asked |
|---|---|---|
| D-001 | Client profile chosen: mid-size SaaS (~100-300 engineers, ~20-50 services, 24/7 customer-facing, few Sev1/Sev2 per month, on-call rotation exists). | Org context and scale |
| D-002 | Primary user: on-call engineer / responder. | Primary users |
| D-003 | Incident commander, communications lead and executives are not selected; user declared commander/comms **out of scope**. | Primary users; scope follow-up |
| D-004 | Current coordination: ad hoc chat + calls; actions/timeline in chat or memory; postmortem written later from recollection. | Current state |
| D-005 | Most severe pain: unclear ownership / who is doing what. Other pain options not selected. | Pain points |
| D-006 | Standalone first: incidents created manually; integrations are later candidates, not baseline. | Integrations |
| D-007 | Lifecycle stage selected: declare and triage only. Coordinate/communicate, track actions and post-incident docs were not selected. | Lifecycle scope |
| D-008 | Success is qualitative: everyone sees owner, status and timeline in one place; documentation as by-product; no numeric targets. | Success criteria |

## Round 2 (resolves OQ-02, OQ-03, OQ-04, OQ-06)
| ID | Statement (user's selection) | Question asked |
|---|---|---|
| D-009 | Scope: all five problem-statement areas (coordinate people, understand what's broken, communicate updates, track actions, document). Supersedes D-007. | OQ-02 |
| D-010 | Ownership: responders self-assign actions and the lead role in the tool; no separate commander persona. | OQ-03 |
| D-011 | Severity: Sev1-Sev3, set by the declarer, changeable by anyone; definitions are placeholders until the client supplies them. | OQ-04 |
| D-012 | Constraints: single organisation, simple access, no compliance regime, evaluation-scale data, no budget/timeline beyond this engagement. "Web app" was offered but is not a decision; technology is G4. | OQ-06 |

## Round 3 (Phase 2 requirements; 2026-12-22)
| ID | Statement (user's selection) | Question asked |
|---|---|---|
| D-013 | Declaration captures title, severity, declarer and time. Affected service/impact and status were not selected. | Triage data |
| D-014 | Responders write status updates; all org members read them; no enforced cadence, only a "last updated" indicator. Resolves OQ-07. | OQ-07 |
| D-015 | Actions: one owner, status open/done, optional due date; actions may remain open after the incident closes as follow-ups. | Actions |
| D-016 | Post-incident: automatic timeline plus a short blameless review (summary, impact, root cause, went well/badly, follow-ups), exportable as text. | Docs |

## Round 4 (2026-12-22)
| ID | Statement (user's selection) | Question asked |
|---|---|---|
| D-017 | Include affected service/impact and incident status (investigating / mitigating / resolved) in the baseline. Resolves OQ-09. | OQ-09 |

## Round 5 (Phase 4 follow-up, 2026-12-22)
| ID | Statement (user's selection) | Question asked |
|---|---|---|
| D-018 | Stack: Python with FastAPI. Resolves OQ-13. | OQ-13 |
| D-019 | "Closed" is a separate state after "resolved" (investigating, mitigating, resolved, closed). Resolves OQ-14. | OQ-14 |
| D-020 | MOD-01 lifecycle: initial status investigating; mitigating may move back to investigating; a closed incident cannot be reopened; any responder may reassign or clear the lead. Resolves OQ-16. | OQ-16 |
| D-021 | MOD-03: the `record` contract as drafted in modules/timeline/spec.md is accepted (resolves OQ-15); last-updated = latest update entry else declaration time; update text max 2000 characters; entries never edited/deleted; no updates on a closed incident (resolves OQ-17). | OQ-15, OQ-17 |
| D-022 | Access layer becomes its own module, MOD-06 `access` (resolves OQ-18a; changes the G3 module list). | OQ-18 |
| D-023 | MOD-06: accounts by administrator script (no self-registration), password minimum 10 characters, 12-hour sessions, 5 failures in 10 minutes cause a 5-minute wait (resolves OQ-21); HTTPS required except on localhost (resolves OQ-22). | OQ-21, OQ-22 |
| D-024 | Reading incidents needs no sign-in: anyone who can reach the app can read; sign-in is required only to write. Resolves OQ-20. | OQ-20 |
| D-025 | Risk accepted for evaluation use: anyone who can reach the app can temporarily lock a known responder out by failing 5 sign-ins (code review CR-02). No per-address throttling is added. | CR-02 |
| D-026 | Responders use laptops only; a phone or narrow-screen layout is not required. Resolves OQ-19. | OQ-19 |
| D-027 | A closed incident is a finished record: severity, details and lead can no longer be changed (status was already terminal). You chose to fix the Medium code-review finding with the proposed behaviour. Resolves OQ-23. | OQ-23, IC-CR-01 |
| D-028 | Accepted as they are (code review): IC-CR-04 (no severity criteria text shown until the client supplies it), TL-CR-03 (MOD-03 reads MOD-01's repository for incident existence and status), TL-CR-06 (timeline order uses the server clock). | IC-CR-04, TL-CR-03, TL-CR-06 |
| D-029 | Actions (you accepted the three recommended answers): (a) an action may be created with nobody owning it yet, the creator is the default owner, any responder can claim an unowned action (first wins) and release or reassign it; BR-003 is read as "never more than one owner"; (b) title and due date can be corrected and a done action can be reopened, with a new timeline event type `action_details_changed`; (c) new actions can be created on a closed incident. Resolves OQ-24, OQ-25, OQ-26. | OQ-24, OQ-25, OQ-26 |
| D-030 | Actions code review: you accepted the eight Low findings AC-CR-01 to AC-CR-08 as they are, with no code change (2026-12-22). Known and unfixed: a bad edit of a missing action shows a server error; an unreadable stored due date breaks two pages; due date lost when a session ends mid-edit; an unknown owner value means "me"; new owner checked just before the transaction; the responder check is copied in two services; only claims are tested with threads; one timeline test note overstates coverage | user, chat |
| D-031 | Incident view (you accepted all four recommended answers, 2026-12-22): (a) OQ-27: MOD-04 owns `/incidents/{id}` and the incident list as the front door; MOD-01's change forms move unchanged to `/incidents/{id}/manage` (a change to the complete MOD-01); (b) OQ-28: "owner(s)" means the incident lead plus the owners of open actions, with counts, and open actions nobody owns named as such; (c) OQ-29: overview timeline newest first, latest 20 entries with a link to the full timeline (which stays oldest first); (d) OQ-30: times stay UTC and labelled, with elapsed words added on the new pages; this differs from ARCHITECTURE's "viewer's local time" and is recorded as a decision | user, chat |
| D-032 | Incident view code review: you accepted the ten Low findings IV-CR-01 to IV-CR-10 as they are, with no code change (2026-12-23). Known and unfixed: a busy-database read says "nothing was saved"; line breaks in updates are lost; Cancel on the close confirmation goes to the overview; responders see change links on a closed incident; small repeats on the overview; times show microseconds; "a GET never writes" is slightly too strong (MOD-06 removes an expired session); the whole timeline is read to show 20 entries; three tests have small tidiness problems; the oversized-id handler answers any overflow with 404 | user, chat |
| D-033 | Review module (you accepted all four recommended answers, 2026-12-23): (a) OQ-31: a review can be saved once the incident is resolved or closed and stays editable after close (D-027 does not apply to it); (b) OQ-32: a review is done when a responder marks it complete, which needs summary and root cause filled in (the other three fields optional); a complete review can be reopened; (c) OQ-33: two timeline events, "review completed" and "review reopened" (two new types in the complete MOD-03); ordinary saves are not recorded, the page shows who saved last and when; (d) OQ-34: the review page and export list all of the incident's actions and call the open ones follow-ups still to do; no new marker on actions | user, chat |
