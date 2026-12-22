# Assumptions Register
Every inferred fact appears here as `Assumed` until the user confirms it (G1).

| ID | Assumption | Basis | Risk if wrong | Status |
|---|---|---|---|---|
| A-01 | Client is a mid-size SaaS with an on-call rotation and a few Sev1/Sev2 incidents per month (volume low enough that a simple tool suffices). | D-001 | Over/under-sizing of architecture | Assumed |
| A-02 | The on-call responder is the sole primary user; commander and comms roles are not designed for (see A-07, OQ-07). | D-002, D-003 | Updates need an audience; see OQ-07 | Assumed |
| A-03 | As-is process is ad hoc chat + calls with no dedicated tooling (see `workflows.md`). | D-004 | Wrong baseline for "improvement" | Assumed |
| A-04 | Product is standalone; no integration is baseline. | D-006 | Manual entry may defeat adoption | Assumed |
| A-05 | Success is qualitative, no numeric targets. | D-008 | Hard to demonstrate value | Assumed |
| A-06 | Scope covers all five areas of F-01 (D-007 superseded). | D-009 | Scope too large for evaluation; prioritise at G2 | Assumed |
| A-07 | No separate commander role: responders self-assign ownership. | D-010 | Ownership pain may persist without a coordinator | Assumed |
| A-08 | Severity is Sev1-Sev3 with placeholder definitions. | D-011 | Client's real model differs | Assumed |
| A-09 | Single org, simple access, no compliance regime, small data volume. | D-012 | Security/privacy design under-scoped | Assumed |
| A-10 | An action carries a required short text, called its title, at most 200 characters (the same limit as an incident title). The client described owner, status and due date only. | D-015, MOD-03 payload list | A different field set or limit is needed | Assumed |
| A-11 | Each of the five text fields of a review holds at most 5,000 characters (a limit I chose; the client named the fields only). | D-016, REQ-010 | A longer review needs a bigger limit; a shorter one fits less | Assumed |
