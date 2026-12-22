# Open Questions
Owner of: every ambiguity, contradiction or gap. Status: Open / Answered / Deferred / Closed.

| ID | Question | Source | Blocks | Owner | Status | Answer |
|---|---|---|---|---|---|---|
| OQ-01 | Is there any real client/company context or source material (transcript, notes, persona), or is discovery a structured Q&A with the user acting as client? | Phase 0 | G1 | User | Answered | No real material supplied; discovery by structured Q&A with user as client (DEC-007) |
| OQ-02 | Lifecycle scope: only "declare and triage" was selected (D-007), but F-01 lists coordinate, communicate, track actions and document. Is the scope narrowed, or were those stages omitted by accident? | D-007, F-01 | G2 | User | Answered | All five areas in scope (D-009); supersedes D-007 |
| OQ-03 | PP-01 (ownership) is the top pain, yet the incident commander is out of scope (D-003). Who assigns/holds ownership during an incident: the responder themselves? | D-003, D-005 | G2 | User | Answered | Responders self-assign (D-010) |
| OQ-04 | Is there a severity model (e.g. Sev1-Sev3) and who sets it? | D-001 | G2 | User | Answered | Sev1-Sev3, set by declarer, changeable by anyone; definitions are placeholders (D-011) |
| OQ-05 | Which tool raises alerts today, and where do people chat? Needed only to decide whether integration is ever a candidate. | D-004, D-006 | G4 | User | Answered | Standalone baseline, integration seam only (DEC-013, approved 2026-12-22) |
| OQ-06 | Constraints: users count, access/auth model, hosting, timeline, budget, compliance. | Phase 1 | G4 | User | Answered | Single org, simple access, no compliance regime, evaluation-scale data (D-012). Hosting/technology (incl. "web app") remains a G4 decision |
| OQ-07 | "Communicate updates" is in scope (D-009) but the communications lead persona is out of scope (D-003). Who writes updates (responder?) and who reads them (other engineers, support, execs)? | D-003, D-009 | G2 | User | Answered | Responder writes, all org reads, no enforced cadence (D-014) |
| OQ-08 | Severity definitions (criteria per Sev1-Sev3): client-supplied or placeholder? | D-011 | G2 | User | Deferred | Placeholders at G2; client definitions would replace them |
| OQ-09 | Affected service/impact and incident status were not selected for declaration (D-013), yet "understand what's broken" is in scope (D-009) and follow-ups imply a resolved state. Are impact and investigating/mitigating/resolved states required (REQ-012)? | D-009, D-013 | G2 | User | Answered | Yes, include impact and status (D-017) |
| OQ-10 | Approve proposed handling for EC-001..EC-008? | edge-cases.md | G2 | User | Answered | Approved all (user, 2026-12-22) |
| OQ-11 | Non-functional needs (availability, performance, audit trail, retention). Small-scale assumed (A-09). | D-012 | G4 | User | Answered | Approved as DEC-015 (2026-12-22) |
| OQ-12 | MOD-01 and MOD-02 record events to MOD-03 (REQ-009). What mechanism (direct call, shared store, event) avoids a circular dependency? | DEPENDENCIES.md | G4 | Claude/User | Answered | DEC-011 approved 2026-12-22 |
| OQ-13 | Does the team/client have a preferred language, framework or skill set for the build? DEC-009 cannot name a stack without it. | DEC-009 | Gate B | User | Answered | Python + FastAPI (D-018, DEC-016) |
| OQ-14 | Is "closed" a state separate from "resolved"? BR-004/EC-006 speak of closing, REQ-012 lists only investigating/mitigating/resolved. | REQ-012, BR-004 | Gate B of MOD-01 | User | Answered | Separate state after resolved (D-019); needs REQ-013 |
| OQ-15 | What is the MOD-03 `record` contract (fields, ordering, failure behaviour)? Draft it in MOD-03's spec before MOD-01's Gate B? | modules/incident-core | Gate B of MOD-01 | Claude/User | Open | |
| OQ-16 | MOD-01 gaps: (a) initial status = investigating? (b) may mitigating move back to investigating? (c) may a closed incident be reopened? (d) may any responder reassign or clear the lead? Proposed in spec: yes, yes, no, yes | modules/incident-core/spec.md | Gate B of MOD-01 | User | Answered | All four accepted by user 2026-12-22 (D-020) |
