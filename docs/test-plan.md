# IndigenousCraft — Test Strategy and QA Checklist

This page lists the QA scenarios. See [verification evidence](verification-evidence.md) for completed runs.

## Levels
1. Python unit tests: validation, authorization, product-type option scoping, business rules.
2. FastAPI integration tests: endpoint status, persistence, authentication and resource visibility.
3. Frontend manual/end-to-end flows: form submission, lightbox, filtering, maps, saved crafts and errors.
4. Release verification: fresh setup, no leaked keys, README commands and instructor architecture compliance.

## Backend test matrix
| ID | Scenario | Expected |
| --- | --- | --- |
| T01 | Register duplicate email/username | Rejected, no duplicate account |
| T02 | Password login valid/invalid | Success for valid, reject invalid |
| T03 | Owner edits own product | Success |
| T04 | Other user edits/deletes product | Forbidden/not exposed |
| T05 | Visitor fetches draft or deleted product | Not publicly accessible |
| T06 | Save and reopen an incomplete draft, then attempt to publish | Entered fields are retained privately. Publish is blocked until required fields are complete |
| T07 | Publish a complete craft with photographs, name, type, photographed place, origin declaration and required description selections | Visible in public Explore |
| T07a | Publish from the editor with Photographed At blank | Publication is blocked, and the same entry can be saved as a draft |
| T08 | Soft delete published product | Hidden from public search/detail |
| T09 | Product with 0 or >10 images | Rejected |
| T10 | Add Kilim Pattern option via Other | Immediately reusable under Kilim Pattern |
| T11 | Query Bowl Pattern after Kilim option added | Kilim option absent |
| T12 | Re-add equivalent option with case/spacing | Defined deduplication behavior; no unintended duplicates |
| T13 | Advanced filter product type + location | AND semantics |
| T14 | Saved crafts owned by user A | User B cannot access |
| T15 | Pagination/Explore | No duplicate product entries within browsing session |
| T16 | Unsupported or malformed image upload | Rejected safely |
| T17 | Password reset expired/reused token | Rejected |

## Frontend checklist
- [ ] Home/Explore loads from backend, not only the sample constant.
- [ ] Search all fields and combined advanced filters.
- [ ] Product Detail navigation, photos, thumbnail, zoom, keyboard close and alt text.
- [ ] Add/Edit single-page photos-first form with validated core fields and optional parts.
- [ ] Draft/Publish/soft-delete and unsaved warning.
- [ ] Type-specific Other/Add New and immediate reuse.
- [ ] Single cultural origin on map; attribution displayed.
- [ ] Private Saved Crafts and My Products tabs.
- [ ] Login/register/error displays.
- [ ] Responsive layout at mobile/tablet/desktop widths.
- [ ] Loading, empty, invalid and network-error states.

## Test evidence policy
For each test store: date, tester, environment, commit SHA, input, observed output, pass/fail and linked issue. Do **not** mark tests passed until executed.

## How to run
- Proposed: `pytest` from backend test environment.
- Frontend: development/browser checks against running FastAPI.
- Exact commands and CI configuration must be recorded when implemented.

## Release gate
No untested high-priority functions presented as complete. Track blockers in #22, #38, #39 and #28.


## Verified draft-branch backend test evidence (28 November 2026)

- The reconstructed feature-branch Python code was executed locally using `python -m pytest backend/tests -q` and **17 tests passed** after implementing stable Explore pagination.
- Earlier MVP runs are recorded in the [verification history](verification-evidence.md). For release checks see [application CI](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47375882645) and [PostgreSQL and Docker CI](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47375882897).
- **These results are automated checks, not a browser acceptance test or production deployment proof.** Manual frontend tests and instructor review remain open in #39 and #28.

## Current live checks

- [ ] Save a chess draft and reopen it with distinct Board and Pieces selections.
- [ ] Publish it and check the detail page signed out, including the photographed location and unverified origin.
- [ ] Verify the live password-reset email with a configured sender and controlled inbox.

[Issue #47](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47) · [Live demo](https://indigenouscraft-swe573.onrender.com/) · [PostgreSQL and Docker checks](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46167228501)
