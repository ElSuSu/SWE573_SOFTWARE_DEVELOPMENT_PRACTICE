# IndigenousCraft — Requirements Traceability Matrix

> SWE573 · Updated 28 November 2026 · The original rows below record the earlier planning baseline. The current-scope rows at the end supersede them where the requirement changed.

Legend: **Prototype** = UI with sample/static data; **Planned** = not implemented; **Draft PR** = unmerged work; **Done** = acceptance criteria verified.

| FR | Requirement area | Development issue(s) | Verification scenario | Current status |
| --- | --- | --- | --- | --- |
| FR-01 | Public browse/search/profiles | #35 #36 | T05, frontend visitor flow | Prototype only |
| FR-02 | Register/login/logout | #31 | T01 T02 | Planned |
| FR-03 | Password reset | #31 | T17 | Planned |
| FR-04 | Public profile | #36 | Profile visibility test | Planned |
| FR-05 | Edit profile/My Products | #36 | Ownership/draft tab test | Planned |
| FR-06 | Photos-first single form | #29 | Form flow | Planned |
| FR-07 | Core craft fields | #29 #32 | T06 T07 | Planned |
| FR-08 | Structured inputs / one story | #29 #32 | Validation and UI tests | Planned |
| FR-09 | Multi-selection / type-scoped lists | #33 | Option selection test | Planned |
| FR-10 | Other/Add New immediate reuse | #33 | T10 T11 T12 | Planned, requirements corrected in #16 |
| FR-11 | One map-based origin | #34 | Location flow | Planned |
| FR-12 | Image upload/cover/reorder/caption | #29 | T09 T16 | Prototype gallery only |
| FR-13 | Eight fields required even for Draft | #29 #32 | T06 | Planned |
| FR-14 | Draft and direct Publish | #32 | T06 T07 | Planned |
| FR-15 | Owner edits published/draft | #32 | T03 T04 | Planned |
| FR-16 | Soft delete | #32 | T08 | Draft PR read filter only |
| FR-17 | Explicit save, unsaved warning | #29 | Form navigation test | Planned |
| FR-18 | Random Explore infinite scroll | #35 | T15 | Sample gallery prototype |
| FR-19 | Normal search all attributes | #35 | Search scenario | Sample subset only |
| FR-20 | Combined AND advanced filters | #35 | T13 | Sample subset only |
| FR-21 | Relevance/newest/oldest sorting | #35 | Sort test | Planned |
| FR-22 | Photo gallery/lightbox/credits | #37 | Detail keyboard/gallery test | Partial UI prototype #44 |
| FR-23 | Same-type Related Crafts max six | #37 | Related matching test | Partial UI prototype |
| FR-24 | Private bookmarks/login modal | #36 | T14 | Planned |
| FR-25 | Copy public link | #36 | Public URL test | Planned |

## Cross-cutting work
- **Backend foundation:** #30 (draft PR #45, not merged), #32 and #33.
- **Backend tests:** #38, QA plan #22.
- **Frontend accessibility/manual QA:** #39.
- **Architecture and course constraints:** #17 #25.
- **Demo and handoff:** #26 #27 #28.
- **Scope management:** #14 #16.

## Review policy
An implementation issue becomes Done only when: (1) merged code or approved artifact exists, (2) acceptance criteria pass, (3) test/demo evidence is attached. A completed design document does **not** imply a feature is running.

Related: [Requirements](requirements.md), [User Stories](user-stories.md), [Test Plan](test-plan.md).

## Current deployment scope

| FR | Issue(s) | Evidence | Remaining check |
|---|---|---|---|
| FR-07, FR-13 | #29, #32, #47 | API accepts required choices on the craft or across its components. | Check the chess draft in the live form. |
| FR-09, FR-10 | #16, #33 | Live Chess Set and Bag endpoints return different attributes. Automated tests cover type-scoped options. | Check the options in the live form. |
| FR-11, FR-27 | #34 | API tests cover unverified origin, photographed location and the independent origin filter. | Reopen the live craft and check both fields. |
| FR-26 | #47 | API tests cover component persistence, editing, invalid selections and material search. | Reopen the live draft and verify the published detail signed out. |

[GitHub Actions](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46167228501)
