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
