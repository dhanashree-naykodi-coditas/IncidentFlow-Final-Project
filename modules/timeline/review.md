# timeline: Review
Status: **Gate B approved by the user, 2026-12-22.** External checklists do not exist here (DEC-001); the review below is my own reading, not a formal checklist run. Critical findings block Gate B.

## Reviews done
| Review | Result |
|---|---|
| Requirements gap check (REQ-004, 009; BR-002, 006; EC-005, 007) | Each maps to a module requirement and at least one test |
| Consistency with incident-core spec | Event names match the MOD-01 spec; MOD-02 event names are provisional until its spec exists |

## Reviews not yet run
None: security/privacy and UX reviews done, see the last sections.

## Findings
| ID | Finding | Severity | Status |
|---|---|---|---|
| TL-F01 | `record` contract is a proposal; MOD-01 (and later MOD-02) depend on it | High | Closed: accepted D-021 |
| TL-F02 | "Last updated" meaning, update length limit and posting on closed incidents are proposals | Medium | Closed: accepted D-021 |
| TL-F03 | MOD-02 event names (`action_*`) are not yet confirmed by an MOD-02 spec | Medium | Accepted (Gate B): MOD-03 owns the list, MOD-02 requests changes |
| TL-F04 | Free-text updates may hold sensitive data; no filtering in baseline | Low | Accepted (Gate B); hint in design |

## Gate B
Not requested. Open Critical findings: none. The approval line (user, date) is added here only when the user approves.

## Security/privacy and UX reviews (2026-12-22; design-level)
Method and shared findings (XC-01..XC-12) are owned by `modules/incident-core/review.md`; they apply to this module and are not copied here. Findings are Proposed until the user agrees.

### Module-specific findings
| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| TL-S01 | The `record` function trusts its caller for the actor; a wrong actor would corrupt the audit trail | Medium | Actor comes only from the session (XC-03); `record` rejects a missing actor (already in spec) | Approved (Gate B) |
| TL-U01 | A closed incident rejects updates; users should not meet that only as an error | Medium | Hide or disable the update form on closed incidents and say why | Approved (Gate B) |
| TL-U02 | Update text is limited to 2000 characters | Low | Show a remaining-characters count | Approved (Gate B) |
| TL-U03 | The update form must be quick to use mid-incident | Medium | Single text box, one submit action, focus returns to the box | Approved (Gate B) |
| TL-U04 | Times are stored in UTC and shown locally; readers in other time zones may misread | Low | Show the time zone beside times | Approved (Gate B) |
| TL-U05 | Order of the timeline list (oldest or newest first) is unspecified | Low | Decide in MOD-04's spec, which owns the combined view | Deferred to MOD-04 spec (Gate B) |

### Result
No Critical findings. No module-specific High findings; the shared High (XC-01) applies.

## Gate B request (2026-12-22)
**Approved by the user in chat, 2026-12-22.** State at approval:
- Documents: all seven present; the `record` contract and the OQ-17 points are accepted (D-021); design, tests and tasks updated for the review findings (design section "Review findings incorporated", tests TL-T13..T17, task TL-K7).
- Dependencies: needs MOD-01 (Gate B approved, not yet built) and MOD-06 (built, Gate C accepted). Build order puts MOD-01's domain and table first, then this module.
- Questions: none open.
- Findings: no Critical or High open. Still open and for you to accept at this gate: **TL-F03** (Medium: the `action_*` event types come from MOD-02, which has no spec yet; proposal: MOD-03 owns the event-type list and MOD-02 will request any change to it, so the names are treated as provisional until then) and **TL-U05** (Low: timeline order is decided in MOD-04's spec). TL-F04 (Low, sensitive text) is covered by the hint in the design. Approving Gate B approves the Proposed Medium/UX findings as designed in (TL-S01, TL-U01..U04, XC-03..XC-06, XC-11) and accepts the Low items as they are.
Approval line: user, 2026-12-22. This also approves the Proposed Medium/UX findings as designed in, accepts the Low items as they are, accepts TL-F03 (MOD-03 owns the event-type list; MOD-02 requests changes) and defers TL-U05 to MOD-04's spec.

## Code review (2026-12-22)
Scope: `src/incidentflow/timeline/` and `tests/timeline/`, `tests/test_live_concurrency.py` against `spec.md`, `design.md`, `tasks.md`. Own review, not a formal checklist run (DEC-001). I did not change the code. Tests: 96 passed (whole suite). Method and shared checks are in [incident-core/review.md](../incident-core/review.md) (Code review section); shared findings XC-13 to XC-15 and the closed-incident question (IC-CR-01) are owned there, not repeated here. Probe: a posted update on a closed incident is refused; entries cannot be edited or deleted even with direct SQL (triggers).

Checked and no finding: `record` validates type, incident and actor, never commits and rolls back with the caller; `post_update` enforces the responder, 2000-character, blank and closed rules; list order is occurred_at then id; `last_updated` follows D-021; output is escaped; no new dependencies.

| ID | Where | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|---|
| TL-CR-01 | `service.py:79-81` (describe), `details_changed` | **The timeline does not show what a details change was.** The new impact or service text is stored (probe payload shows old and new) but the entry reads only "Details updated: impact changed". The timeline is the record of what happened, so the new value should be visible | Medium | Show old and new values in the description (shortened to a sensible length); data is already stored, so no schema change | Fixed 2026-12-22 |
| TL-CR-02 | `web.py:26` | The remaining-characters counter is an `aria-live="polite"` region updated on every keystroke, so screen readers announce each change | Low | Announce only at milestones (for example 100 and 0 left) or drop the live region | Fixed 2026-12-22 |
| TL-CR-03 | `service.py:9,48` | MOD-03 reads MOD-01's repository directly to check an incident exists and its status. The design says MOD-03 asks MOD-01 for this, and this couples the two modules' storage | Low | Accept and record the deviation (TL-N08), or later move the check behind a small read function owned by MOD-01 | Accepted by user 2026-12-22 (D-028); deviation recorded as TL-N08 |
| TL-CR-04 | `web.py:58` | The web page tells "incident not found" apart from other rejections by comparing message text | Low | Use a separate exception class | Fixed 2026-12-22 |
| TL-CR-05 | `service.py:84` (describe, last line) | Entries of the MOD-02 `action_*` types print the raw payload dictionary | Low | Deferred: MOD-02 supplies readable wording when it is built (TL-F03) | Fixed 2026-12-22 with MOD-02 (AN-07) |
| TL-CR-06 | `db.py` (`utcnow`), `repository.py` (list_for) | Times come from the app clock. If the clock steps backwards, a later entry can sort before an earlier one (order is by time, then id) | Low | Accept at evaluation scale (single server) | Accepted by user 2026-12-22 (D-028) |

### Result
No Critical or High findings. One Medium (TL-CR-01) and five Low. Gate C is not requested.
### Fixes after the code review (2026-12-22)
Fixed: TL-CR-01 (details entries now show old and new values), TL-CR-02 (counter announces only at 100, 50, 10 and 0 left), TL-CR-04 (own exception for a missing incident). Shared fixes XC-13 to XC-15 are in [incident-core/review.md](../incident-core/review.md). Still open: TL-CR-03 (needs your acceptance), TL-CR-06 (proposed accept); TL-CR-05 deferred to MOD-02. No Medium finding is open. Gate C is not requested.
## Gate C request (2026-12-22)
**Awaiting your acceptance.** Evidence, from a fresh run just before this request:
- Tests: `pytest tests` gives 116 passed, 0 failed (access 27, incident-core and timeline 62 including a live-server concurrency test, plus the review-fix tests).
- Tasks: all done in `tasks.md`.
- Findings: no Critical, High or Medium finding is open. Fixed after the code review: TL-CR-01, TL-CR-02, TL-CR-04 (and the shared XC-13 to XC-15). Accepted by you (D-028): IC-CR-04, TL-CR-03, TL-CR-06. TL-CR-05 is deferred to MOD-02 (its job). Decisions D-027 (closed incidents read-only) and D-028 are recorded.
- Limits you would be accepting: no real browser or screen-reader check (structure and text only); IC-T10 "open actions stay open" can only be proven once MOD-02 exists; a long timeline is shown in full (no paging, A-09); the event-type list needs a schema change when MOD-02 adds types (TL-N02); my own review, not a formal checklist run (DEC-001).
- Cross-module: this request covers MOD-01 `incident-core` and MOD-03 `timeline` together because they share code and tests; each is accepted separately in its own review file.
Gate C accepted by the user in chat, 2026-12-22. Module complete. Accepted limits and open items are those listed in the Gate C request above; TL-CR-05 stays with MOD-02.
### Code review of the MOD-02 change (2026-12-22)
The change in `repository.py` (new type, one-time rebuild) and `service.py` (action wording) was reviewed together with MOD-02: see [actions/review.md](../actions/review.md), Code review section. No finding against this module apart from AC-CR-08 (test wording). TL-CR-05 is fixed.
