# review: Implementation notes
Owner of: deviations and decisions made while building MOD-05. Code: `src/incidentflow/review/` (`domain.py`, `repository.py`, `service.py`, `web.py`). Tests: `tests/review/` (`test_review_service.py`, `test_review_web.py`, `test_live_review.py`).

| ID | Note | Related |
|---|---|---|
| RVN-01 | Built in task order. The Review table is created at start-up (`main.py`, after the actions table). The MOD-01 test that asserted "no review table exists" now asserts "closing creates no review row" (the table exists, empty) | RV-K3, EC-008 |
| RVN-02 | MOD-03 change (RV-K1, D-033): two new event types and two sentences of wording. The existing migration test removed the old type list by text; it now removes both new types as well. The one-time rebuild for older databases needed no change | TL-N10, RV-T27 |
| RVN-03 | Shared read helper: the private read-transaction helper of MOD-04 moved to `db.read_snapshot` so the export and the overview use the same code. Behaviour unchanged; all MOD-04 tests still pass | IV-F08 |
| RVN-04 | MOD-04 change (RV-K6): the overview reads the review state inside its one read transaction (new field `review_state`) and shows a "Review" row (state in words, link) and two links (Review, Export as text). Still no form on that page | RV-F09, RV-T26 |
| RVN-05 | MOD-06 change (RV-K6): `DRAFT_FIELDS` gained `summary`, `root_cause`, `went_well`, `went_badly` (`impact` was already there) and `ui.py` their labels, so an ended session or a conflict gives typed review text back | RV-F10, RV-T16 |
| RVN-06 | Deviation from the spec text, now in the spec: an export timeline entry takes two lines, a header (time, person, event type) and the description on its own indented line, so the description is indented like every other free-text line. The spec's example is updated | RV-S01, RV-T22 |
| RVN-07 | Refusals: a too-long field, a blank save or a missing summary/root cause shows the form again (400) with the typed text; a version conflict or a closed-for-review incident uses the shared error page (409) with the typed text, as RV-T12 says. A complete review saved again with identical text is "no change" (not an error) | RV-T03, T07, T10, T12 |
| RVN-08 | `Exported <time>` has minute precision (`YYYY-MM-DD HH:MM`, UTC); times inside the export are the stored UTC values | RV-F11 |
| RVN-09 | The review text is shown read-only with the stylesheet rule `.pre{white-space:pre-wrap}` so line breaks show; no inline style | RV-U07, IV-CR-02 |
| RVN-10 | Version check is two layers: the version is compared inside the write-locked transaction, and the update is conditional on the version with the row count checked. Mutation checks confirm each layer is covered by a test | RV-F05, RV-T11 |
| RVN-11 | Mutation check (temporary copy, 12 deliberate breaks): version check removed, version not in the SQL, any status writable, completion needing nothing, free text not indented, no completed event, unescaped review text, export served as HTML, anyone may write, complete review editable, overview without the review row, no rollback on a timeline failure. Tests failed for every one | RV-K8 |
| RVN-12 | Not checked: a real browser or screen reader; only the page text and structure | XC-11 |
