# timeline: Tests
Owner of: scenarios and (later) results. Status: Proposed. No tests are run before Gate B.

| ID | Scenario | Expected | Covers |
|---|---|---|---|
| TL-T01 | Responder posts an update | Entry with system time, actor, text | R01 |
| TL-T02 | Blank text; text of 2001 characters | Rejected, nothing saved | R01 (OQ-17) |
| TL-T03 | `record` called with a valid type for an existing incident | Entry saved; id returned | R02 |
| TL-T04 | `record` with unknown type, unknown incident, missing actor | Rejected, nothing saved | R02 |
| TL-T05 | Caller's transaction rolls back after `record` | No entry remains | R02, DEC-011 |
| TL-T06 | Any attempt to edit or delete an entry | No such operation exists; table has no update/delete path | R03 |
| TL-T07 | Two updates at the same instant | Both kept; order by time then id | R04, EC-007 |
| TL-T08 | last_updated with updates; with none | Latest update time; declaration time | R05 (OQ-17) |
| TL-T09 | Non-responder posts; non-responder lists | Post rejected; list works | R06 |
| TL-T10 | Post on a closed incident | Rejected with reason | OQ-17 |
| TL-T11 | Duplicate-suspect note posted as an update | Stored as an ordinary update | R07, EC-005 |
| TL-T12 | List for an incident with MOD-01 and MOD-02 events | All shown in time order | R02 |

Results: none yet.
