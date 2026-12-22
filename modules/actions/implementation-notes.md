# actions: Implementation notes
Owner of: deviations and decisions made while building MOD-02. Code: `src/incidentflow/actions/`; MOD-03 change in `timeline/repository.py` and `timeline/service.py`. Tests: `tests/actions/`, `tests/timeline/test_migration.py`.

| ID | Note | Related |
|---|---|---|
| AN-01 | Event payloads carry more than the MOD-03 spec lists so the timeline reads well: the action's title in every action event, names with ids for owners, and the due date in `action_created`. `action_details_changed` carries `{action_id, title, changes: {field: {old, new}}}` | D-029, TL-CR-05 |
| AN-02 | At creation the owner is the creator or nobody yet, as the spec says; naming another person at creation is not offered (reassign after) | spec, OQ-24 |
| AN-03 | Due date uses the browser date picker (`type="date"`); the server accepts only YYYY-MM-DD and shows a message otherwise. "Today" for overdue is the server's UTC date, read per request | AC-F04 |
| AN-04 | Claim and mark done/reopen are one-click forms on the list page; reassign and edit live on the action's own page. Result messages come from the shared fixed list in `ui.py` (new `action-*` keys) | IC-CR-02 pattern |
| AN-05 | A one-line "Actions" link was added to the incident page (a change to complete MOD-01's template; MOD-04 will replace it) | AC-F05 |
| AN-06 | MOD-03 change (AC-K1): `action_details_changed` added to the allowed types. On start, an older database is rebuilt once in one transaction, every entry copied unchanged, triggers and index recreated; a failed rebuild changes nothing. **Copy the database file before the first start after this upgrade** (DEC-015 backup = file copy) | TL-N02, D-029 |
| AN-07 | The timeline wording for action events was added to MOD-03's `describe` (resolves TL-CR-05) | TL-CR-05 |
| AN-08 | Read functions for MOD-04 and MOD-05 are module-level in `actions/service.py`: `get_action`, `list_for_incident`, `open_for_incident` | actions-R11 |
| AN-09 | Reads the incident's existence through MOD-01's repository, the pattern accepted in D-028 | AC-F07 |
| AN-10 | A deactivated owner stays owner and is shown by name; any responder can reassign. No paging or deletion | AC-F08, AC-F09 |
| AN-11 | Layout is laptop-width plain HTML with labelled fields, table captions and "Overdue" as a word. Not checked in a real browser or with a screen reader | XC-11, AC-U01 |
