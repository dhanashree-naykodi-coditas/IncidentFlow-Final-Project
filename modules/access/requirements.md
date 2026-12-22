# access: Requirements
Owner of: module-level refinements only. Project requirements stay in `docs/requirements/`. Status: Proposed.

| ID | Refines | Statement | Status |
|---|---|---|---|
| access-R01 | REQ-014 | A person signs in with a name and password and is identified for the whole session | Proposed |
| access-R02 | REQ-014, BR-006 | Only people flagged as responders can make changes; the check is made on the server | Proposed |
| access-R03 | REQ-014 | Every change is attributed to the signed-in person taken from the session, never from the request | Proposed |
| access-R04 | BR-006 | Reading incidents is available to all organisation members; whether sign-in is required to read is pending (OQ-20) | Proposed |
| access-R05 | DEC-012 | Passwords are stored only as salted, slow hashes; never logged or shown | Proposed |
| access-R06 | XC-04 | State-changing requests carry a request-forgery token that the module issues and checks | Proposed |
| access-R07 | REQ-003, REQ-006 | The module lists people so other modules can offer a choice of owner or lead | Proposed |
| access-R08 | XC-11 | Sign-in is usable by keyboard and does not reveal whether the name or the password was wrong | Proposed |

Gaps: OQ-20, OQ-21 in `docs/OPEN_QUESTIONS.md`.
