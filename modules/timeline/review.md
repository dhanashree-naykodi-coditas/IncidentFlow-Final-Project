# timeline: Review
Status: **Gate B not requested.** External checklists do not exist here (DEC-001); the review below is my own reading, not a formal checklist run. Critical findings block Gate B.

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
| TL-F03 | MOD-02 event names (`action_*`) are not yet confirmed by an MOD-02 spec | Medium | Open; settle when MOD-02 is drafted |
| TL-F04 | Free-text updates may hold sensitive data; no filtering in baseline | Low | Noted; for the security review |

## Gate B
Not requested. Open Critical findings: none. The approval line (user, date) is added here only when the user approves.

## Security/privacy and UX reviews (2026-12-22; design-level)
Method and shared findings (XC-01..XC-12) are owned by `modules/incident-core/review.md`; they apply to this module and are not copied here. Findings are Proposed until the user agrees.

### Module-specific findings
| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| TL-S01 | The `record` function trusts its caller for the actor; a wrong actor would corrupt the audit trail | Medium | Actor comes only from the session (XC-03); `record` rejects a missing actor (already in spec) | Proposed |
| TL-U01 | A closed incident rejects updates; users should not meet that only as an error | Medium | Hide or disable the update form on closed incidents and say why | Proposed |
| TL-U02 | Update text is limited to 2000 characters | Low | Show a remaining-characters count | Proposed |
| TL-U03 | The update form must be quick to use mid-incident | Medium | Single text box, one submit action, focus returns to the box | Proposed |
| TL-U04 | Times are stored in UTC and shown locally; readers in other time zones may misread | Low | Show the time zone beside times | Proposed |
| TL-U05 | Order of the timeline list (oldest or newest first) is unspecified | Low | Decide in MOD-04's spec, which owns the combined view | Open |

### Result
No Critical findings. No module-specific High findings; the shared High (XC-01) applies.

