# Decision Log
Owner of: each decision with alternatives and reasons. Status: Proposed / Approved / Rejected / Superseded.

| ID | Decision | Alternatives | Reason | Status | Date |
|---|---|---|---|---|---|
| DEC-001 | Self-contained repository; no external FDE workspace/templates (`<WS>`) | Locate a shared workspace | None exists on this machine; user chose to proceed self-contained | Approved | 2026-12-22 |
| DEC-002 | Repository structure as in CLAUDE.md; `src/` and `tests/` deferred until Gate B | Create full tree upfront | Avoids implying implementation or modules before approval | Approved | 2026-12-22 |
| DEC-003 | Explicit user approval at every gate G0–G4, Gate B, Gate C | Batch G1–G3 | Maximum steering visibility | Approved | 2026-12-22 |
| DEC-004 | Single-agent by default; subagents/workflows only with user opt-in per use | Always use parallel review agents | Cost control and traceable reasoning | Approved | 2026-12-22 |
| DEC-005 | Session records are produced only via the user's `/export`; `/fde-session-close` not used | Use session-close skill | User requirement: exports by `/export` only | Superseded by DEC-008 | 2026-12-22 |
| DEC-006 | Local `git init` only; no remote or push without user confirmation | Create remote | No remote supplied | Proposed | 2026-12-22 |
| DEC-007 | Discovery runs as structured Q&A with the user as client; inferred facts go to the Assumptions register | Wait for real transcript | No client material supplied; user approved the proposed approach | Approved | 2026-12-22 |
| DEC-008 | Claude exports every session via the app's `export_transcript` tool and converts JSONL to labelled plain text in `sessions/sessN.txt`; no overwrites; verified and reported each time | User runs `/export` manually (DEC-005) | User's explicit chat authorisation 2026-12-22 ("do not ask me to manually export every session") | Approved | 2026-12-22 |
