# CLAUDE.md — Incident Coordination FDE Engagement

Read this at the start of every session. Then read `docs/PROGRESS.md` and `docs/OPEN_QUESTIONS.md`.

## Engagement
FDE evaluation. Problem statement (verbatim): "When a production system goes down, engineering teams need to coordinate people, understand what's broken, communicate updates, track actions, and document what happened."
Goal: demonstrate product thinking, discovery, requirements engineering, technical decision-making, SDD discipline and effective steering. Code completeness is NOT the primary criterion.

## Non-negotiable rules
1. Documentation first (Spec-Driven Development). No code before a module passes **Gate B**.
2. Do not define modules, technology or architecture until the relevant gate is approved by the user. The problem statement's five verbs are NOT modules.
3. Nothing is "Approved" unless the user said so in chat. Use these labels: `Assumed`, `Candidate`, `Proposed`, `Approved`, `Rejected`.
4. Never turn an unresolved discussion point into an Approved requirement/rule. Log it in `docs/OPEN_QUESTIONS.md`.
5. One owner per fact. Link by ID; never copy text between files.
6. Raw inputs in `docs/discovery/raw/` are never edited.
7. Do not invent facts about a client, company or users. Anything inferred is tagged `Assumed` in `docs/discovery/assumptions.md`.
8. Never record secrets or personal data.

## Session exports (mandatory; DEC-008, user-authorised 2026-12-22, supersedes DEC-005)
- Claude exports each session automatically with the app's transcript-export tool (`export_transcript`, `self`) and, because it yields JSONL in a zip, converts it to plain text. Do not ask the user to run `/export`.
- Save as `sessions/sessN.txt`, sequential numbering. Never overwrite an existing file. Each converted file starts with a header identifying it as a CONVERTED TRANSCRIPT, not a native `/export`.
- Preserve all user and assistant messages in order; no summaries. Thinking blocks and app metadata are omitted and the header says so. An export covers only the conversation up to the moment it is taken; say so in the header.
- Verify each file after creation (entries, user messages present) and report filename and method. If export is unavailable, say so; never claim success.
- Do not use `/fde-session-close`. Commit exports progressively. Push only if a remote is configured and the user confirms.

## Workflow and gates
| Phase | Output | Gate |
|---|---|---|
| 0 Foundation | CLAUDE.md, skeleton | G0 structure approved |
| 1 Discovery | `docs/discovery/*`, open questions | G1 discovery reviewed, questions answered/deferred |
| 2 Business requirements | `docs/requirements/*` | G2 requirements baseline approved |
| 3 Module identification | proposed module list + `DEPENDENCIES.md` | G3 module list approved |
| 4 Architecture and decisions | `ARCHITECTURE.md`, `DECISIONS.md` | G4 tech decisions approved |
| 5 Per-module SDD | `modules/<m>/` 7 files + reviews | Gate B approved, no open Critical finding |
| 6 Implementation | `src/`, `tests/` (created only after Gate B) | |
| 7 Verification | test results, code review, `PROGRESS.md` | Gate C accepted |
Stop at each gate, present a summary and unresolved items, and wait for explicit approval.

## Structure
- `docs/` project-level: `discovery/`, `requirements/`, `PROJECT_CONTEXT.md` (facts only), `OPEN_QUESTIONS.md`, `ARCHITECTURE.md`, `DECISIONS.md`, `DEPENDENCIES.md`, `TRACEABILITY.md`, `PROGRESS.md`.
- `modules/<module-name>/` only for approved modules. Mandatory files: `plan.md requirements.md spec.md design.md tasks.md tests.md review.md`. Optional (only if needed): `research.md decisions.md implementation-notes.md`.
- `sessions/` session transcripts (`sessN.txt`) per the Session exports rules.
- `src/`, `tests/` do not exist until Gate B for a module.

## ID conventions
`D-NNN` discovery statement · `SH-NN` stakeholder · `PP-NN` pain point · `A-NN` assumption · `OQ-NN` open question · `REQ-NNN` requirement · `BR-NNN` business rule · `EC-NNN` edge case · `DEC-NNN` decision · `MOD-NN` module. Module-local IDs are prefixed with the module name.

## Skills to use by phase
Discovery: `fde-discovery-analysis` · Requirements: `fde-requirements-analysis`, `fde-edge-cases` · Design: `fde-architecture-db-design`, `fde-api-design-review` · Module docs: `fde-sdd-module` · Testing: `fde-test-strategy` · Reviews: `fde-security-privacy-review`, `fde-uiux-review`, `fde-code-review` · Delivery: `fde-devops-plan`.
`fde-onboard-client`, `fde-onboard-repo` and `fde-session-close` are user-invoked only and assume a workspace that does not exist here (DEC-001); do not run or replicate them.
Subagents/workflows only with the user's opt-in per use (see DEC-004).

## Working style
- At the end of each step: say what changed and what is unresolved.
- Update `docs/PROGRESS.md` and `docs/TRACEABILITY.md` whenever artefacts change.
- Keep documents concise and focused on their responsibility.
