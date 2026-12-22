# access: Review
Status: **Gate B requested 2026-12-22, awaiting approval.** External checklists do not exist here (DEC-001); this is my own design-level walk-through, not a formal checklist run. Findings are Proposed until the user agrees. Shared findings XC-01..XC-12 are owned in `modules/incident-core/review.md`.

## Reviews done
| Review | Result |
|---|---|
| Requirements gap check (REQ-014, BR-006, DEC-012) | Each maps to a module requirement and at least one test; REQ-014 is Approved |
| Security/privacy walk-through | See findings |
| UX/accessibility walk-through | See findings |

## Findings
| ID | Finding | Severity | Proposed fix | Status |
|---|---|---|---|---|
| AX-S01 | XC-01 (no owner for access) | High | Closed by creating this module | Closed |
| AX-S02 | Passwords must not be stored or logged in the clear | Medium | Salted slow hash; test AX-T07 | Proposed (in design) |
| AX-S03 | Repeated guesses at a password | Medium | Throttle after 5 failures (accepted, D-023) | Proposed (in spec) |
| AX-S04 | Session fixation and cookie exposure | Medium | New id at sign-in; HttpOnly, SameSite, Secure over HTTPS | Proposed (in design) |
| AX-S05 | If the app is served over plain HTTP on a network, passwords and session cookies are readable by others on it. DEC-014 allows an internal host without TLS | **High** | Require HTTPS except on localhost, or the user explicitly accepts the risk for evaluation use | Closed: HTTPS required (D-023) |
| AX-S06 | Administrator step is outside the web app; a mistake there affects access | Low | Document the script's usage in implementation notes; accept | Proposed |
| AX-S07 | Seeded/example accounts must never ship with real or default passwords | Medium | Example file holds placeholders only; script generates passwords at set-up | Proposed (in design) |
| AX-S08 | Reading is open to anyone who can reach the app, and incident text may be sensitive (XC-07) | Medium | Accepted by user choice (D-024) for a single organisation (D-012); host the app on an internal network only; revisit if a compliance regime appears | Accepted, D-024 |
| AX-U01 | Sign-in failure messages | Low | Generic message (in spec) | Proposed |
| AX-U02 | Session expiry in the middle of writing an update loses text | Medium | Keep typed text where practical (in spec) | Proposed |
| AX-U03 | Sign-in screen accessibility | Low | Keyboard use, labelled fields (XC-11) | Proposed |

## Gate B
**Requested from the user 2026-12-22; awaiting approval.** Open Critical findings: none. No High is open (AX-S05 closed by D-023); OQ-20 answered (D-024). No open question remains for Gate B. Medium/Low findings stay Proposed and are carried into implementation notes if approved. The approval line (user, date) is added only when the user approves.
