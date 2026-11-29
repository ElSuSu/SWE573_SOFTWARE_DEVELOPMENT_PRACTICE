# Requirements traceability

[Live demo](https://indigenouscraft-swe573.onrender.com/) · [PostgreSQL and Docker checks](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46167228501)

| FR | Area | Issue(s) | Evidence or remaining check |
|---|---|---|---|
| FR-01 | Public browse/search/profiles | [#35](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/35) [#36](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/36) | API and live catalog check |
| FR-02 | Register/login/logout | [#31](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/31) | API tests |
| FR-03 | Password reset | [#31](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/31) | API tests; live SMTP unverified |
| FR-04 | Public profile | [#36](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/36) | API visibility tests |
| FR-05 | Edit profile/My Products | [#36](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/36) | API ownership tests |
| FR-06 | Photos-first single form | [#29](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29) | Form implemented; live walkthrough open |
| FR-07 | Core craft fields | [#29](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29) [#32](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/32) | API validation tests |
| FR-08 | Structured inputs / one story | [#29](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29) [#32](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/32) | Form and API model |
| FR-09 | Multi-selection / type-scoped lists | [#33](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/33) | API option tests; live options check |
| FR-10 | Other/Add New immediate reuse | [#33](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/33) | API sharing tests |
| FR-11 | Cultural origin or unverified | [#34](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/34) | API origin tests; live picker check open |
| FR-12 | Image upload/cover/reorder/caption | [#29](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29) | Upload API and gallery; live walkthrough open |
| FR-13 | Incomplete drafts and required publication fields | [#29](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29) [#32](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/32) | API validation tests |
| FR-14 | Draft and direct Publish | [#32](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/32) | API lifecycle tests |
| FR-15 | Owner edits published/draft | [#32](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/32) | API ownership and edit tests |
| FR-16 | Soft delete | [#32](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/32) | API soft-delete tests |
| FR-17 | Explicit save, unsaved warning | [#29](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29) | Earlier Chromium coverage |
| FR-18 | Random Explore infinite scroll | [#35](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/35) | Explore implemented; full browser check open |
| FR-19 | Normal search all attributes | [#35](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/35) | API search tests |
| FR-20 | Combined AND advanced filters | [#35](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/35) | API combined-filter tests |
| FR-21 | Relevance/newest/oldest sorting | [#35](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/35) | API sorting coverage |
| FR-22 | Photo gallery/lightbox/credits | [#37](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/37) | Gallery implemented; mobile gesture check open |
| FR-23 | Same-type Related Crafts max six | [#37](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/37) | API max-six results; View More open |
| FR-24 | Private bookmarks/login modal | [#36](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/36) | API bookmarks; guest-to-save continuation open |
| FR-25 | Copy public link | [#36](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/36) | Copy Link implemented; live check open |
| FR-26 | Component-level craft details | [#47](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47) | API create/edit/search tests; live chess draft and detail check open |
| FR-27 | Separate photographed location | [#34](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/34) [#47](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47) | API persists photographed location independently; publication validation test |
| FR-28 | Structured appearance and making information | [Craft examples](craft-examples.md) | API and Chromium save/reopen tests |
| FR-29 | Whole-craft or part-based description | [Craft design](craft-design.md) | API and Chromium mode tests |
| FR-30 | Separate photographed location and origin maps | [Craft design](craft-design.md) | API coordinate round trip and Chromium origin map check |
| FR-31 | Report-based moderation | [#46](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/46) | Backend integrity tests and [Chromium report-to-admin journey](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46281556883) |
