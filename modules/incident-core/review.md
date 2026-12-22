# incident-core: Review
Status: **Gate B approved by the user, 2026-12-22.** External checklists do not exist here (DEC-001); the reviews below are my own reading of the documents, not a formal checklist run. Severity: Critical blocks Gate B.

## Reviews done
| Review | Result |
|---|---|
| Requirements gap check (REQ-001..003, 009, 012, 013; BR-001..004, 006; EC-001..004, 006, 008) | Each maps to a module requirement and at least one test (see tables in `requirements.md`, `tests.md`) |
| Spec/design consistency | No contradictions found |

## Reviews not yet run
None: security/privacy and UX reviews done, see the last sections.

## Findings
| ID | Finding | Severity | Status |
|---|---|---|---|
| IC-F01 | MOD-03 `record` contract is not written, so MOD-01's event behaviour cannot be fully verified | High (not Critical: blocks IC-K4, not the spec) | Closed: contract accepted D-021 |
| IC-F02 | Unspecified: initial status, backward status moves, reopen of closed, lead reassignment rules | Medium | Closed: answered D-020 |
| IC-F03 | EC-005 (duplicates) has no behaviour here beyond "no merge"; manual note is a MOD-03 update | Low | Noted |
| IC-F04 | Severity criteria are placeholders | Low | Open, OQ-08 |

## Gate B
Not requested. Open Critical findings: none. Approval line (user, date) is added here only when the user approves.

## Security/privacy and UX reviews (2026-12-22; design-level, no code exists)
Method: my own walk-through of the specs and designs of MOD-01 and MOD-03 against the decisions DEC-009..016. The standard checklists and dependency check do not exist or do not apply yet (DEC-001, no code). Findings are **Proposed** until the user agrees. Shared (cross-cutting) findings are owned here and referenced by ID from `modules/timeline/review.md`.

### Data inventory
| Data | Where | Who sees it |
|---|---|---|
| Person name, responder flag, credentials | Access layer (DEC-012) | Names: all org members; credentials: nobody (hashed) |
| Incident title, service, impact, update text (free text, may hold sensitive details) | Incident and TimelineEvent tables | All org members (BR-006) |
| Actor and times | TimelineEvent | All org members |
No financial or government identifiers are expected.

### Shared findings
| ID | Area | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|---|
| XC-01 | Security | No module or document owns the access layer (accounts, password storage, sessions). MOD-01 and MOD-03 both depend on it (DEC-012) | **High** | Specify it before Gate B, either as a new module through a G3 change or as a project-level section; user decides (OQ-18) | Owner decided: MOD-06 (D-022); its spec is still to be drafted |
| XC-02 | Security | Read access unclear: must organisation members log in to read, or is reading open on the network? BR-006 and DEC-012 are ambiguous | Medium | Answer in OQ-18 | Closed: reading is open (D-024); residual risk AX-S08 accepted |
| XC-03 | Security | Actor must come from the authenticated session, never from the form or request | Medium | Add to both designs; test it | Approved (Gate B) |
| XC-04 | Security | State-changing forms in server-rendered pages need request-forgery (CSRF) protection | Medium | Add to both designs; test it | Approved (Gate B) |
| XC-05 | Security | Free text (title, service, impact, updates) is shown to other users: stored script injection unless output is escaped | Medium | Escape all output by default; add a test with markup input | Approved (Gate B) |
| XC-06 | Security | Responder-only writes must be enforced on the server, not by hiding buttons | Medium | Already in specs and IC-T11/TL-T09; state it in both designs | Approved (Gate B) |
| XC-07 | Privacy | Updates may contain sensitive text; no filtering | Low | Show a short "do not paste secrets or personal data" hint; no filtering in baseline | Accepted (Gate B) |
| XC-08 | Security | Append-only timeline is enforced in code, not by the database | Low | Accept at evaluation scale; optional database guard later | Accepted (Gate B) |
| XC-09 | Security | No rate limiting or abuse controls | Low | Accept (single org, evaluation scale, A-09) | Accepted (Gate B) |
| XC-10 | Privacy | Person names are kept indefinitely; no removal process (DEC-015) | Low | Accept; revisit if a compliance regime appears | Accepted (Gate B) |
| XC-11 | UX/accessibility | No accessibility requirement exists in any spec | Medium | Baseline: all controls keyboard-usable, form fields labelled, severity and status never shown by colour alone. No compliance claim | Approved (Gate B) |
| XC-12 | UX | Users' devices, network and time of use are unknown (on-call responders may use phones at night) | Medium | Answer in OQ-19; until then design pages to be usable on a narrow screen | Closed: laptop only (D-026) |

### MOD-01 UX findings
| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| IC-U01 | Declaration happens under pressure | Medium | One short form: title and severity required, rest optional (matches spec); no silent default severity; show the placeholder severity criteria (OQ-08) | Approved (Gate B) |
| IC-U02 | Invalid status moves would only fail after submit | Medium | Offer only the valid next statuses for the current status | Approved (Gate B) |
| IC-U03 | Closed is terminal (D-020) and cannot be undone | Medium | Ask for confirmation before closing | Approved (Gate B) |
| IC-U04 | Another responder may change the incident while someone has the page open (EC-001) | Medium | Show the conflict result clearly (who now owns it); show last-changed time on the page | Approved (Gate B) |

### Result
No Critical findings. One High (XC-01) must be resolved or explicitly accepted by the user before Gate B.

## Gate B request (2026-12-22)
**Approved by the user in chat, 2026-12-22.** State at approval:
- Documents: all seven present; spec, design, tests and tasks updated for the accepted answers (D-020, D-021) and for the review findings (design section "Review findings incorporated", tests IC-T14..T18, task IC-K8).
- Dependencies: MOD-06 `access` is built and accepted (Gate C); the MOD-03 `record` contract is accepted (D-021) but MOD-03 itself has no Gate B yet, so IC-K4 cannot be built before MOD-03 is.
- Findings: no Critical or High open. IC-F01, IC-F02 closed; IC-F03 noted; IC-F04 (placeholder severity criteria, OQ-08) open and accepted as a placeholder per G2. Medium shared findings XC-03..XC-06, XC-11 and UX findings IC-U01..IC-U04 are Proposed and now designed in; approving Gate B approves them. XC-07..XC-10 (Low) are proposed to be accepted as they are.
- OQ-19 answered by you: laptop only (D-026). No open question remains for this gate.
Approval line: user, 2026-12-22. This also approves the Proposed Medium/UX findings (XC-03..XC-06, XC-11, IC-U01..IC-U04) as designed in, and accepts XC-07..XC-10 and IC-F04 as they are.
