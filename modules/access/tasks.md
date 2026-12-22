# access: Tasks
Status: Approved (Gate B, 2026-12-22). Blocked until Gate B. Build order: first, because MOD-01 and later modules call it.

| ID | Task | Depends on | Tests | State |
|---|---|---|---|---|
| AX-K1 | Person and Session tables | design | AX-T12 | Not started |
| AX-K2 | Password hash and verify functions | design | AX-T07, T11 | Not started |
| AX-K3 | Sign-in, sign-out, session expiry, fixation guard | K1, K2 | AX-T01..T03, T09 | Not started |
| AX-K4 | Guards: current_person, require_responder | K3 | AX-T04..T06 | Not started |
| AX-K5 | Request-forgery token issue and check | K3 | AX-T08 | Not started |
| AX-K6 | Failed-sign-in throttle | K3 | AX-T10 | Not started |
| AX-K7 | Administration script and example configuration (no real passwords) | K1, K2 | AX-T11 | Not started |
| AX-K10 | Refuse sign-in over plain HTTP except on localhost | K3 | AX-T15 | Not started |
| AX-K8 | Sign-in/sign-out pages | K3 | AX-T13 | Not started |
| AX-K9 | Keep read routes free of sign-in; guard every write route | K4 | AX-T14 | Not started |
