# Requirements traceability

[Live demo](https://indigenouscraft-swe573.onrender.com/) · [PostgreSQL and Docker checks](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46167228501)

Completed means documented, tested and deployed. Not completed identifies requirements with an outstanding acceptance check. A completed workflow can still have separate production follow-up.

| FR | Area | Issue(s) | Status | Evidence or remaining check |
|---|---|---|---|---|
| FR-01 | Public browse/search/profiles | [#35](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/35) [#36](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/36) | Not completed | API and live catalog check |
| FR-02 | Register/login/logout | [#31](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/31) | Completed | API tests |
| FR-03 | Password reset | [#31](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/31) | Not completed | Token and HTTPS transport tests; verified sender and live inbox delivery pending |
| FR-04 | Public profile | [#36](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/36) | Completed | [Profile display and avatar test](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47135148650) |
| FR-05 | Edit profile/My Products | [#36](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/36) | Completed | [Owner avatar upload and editor test](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47135148650) |
| FR-06 | Photos-first single form | [#29](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29) | Not completed | Single-page editor exercised in Chromium; physical phone checks tracked in #29 |
| FR-07 | Core craft fields | [#29](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29) [#32](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/32) | Not completed | API validation tests |
| FR-08 | Structured inputs / one story | [#29](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29) [#32](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/32) | Not completed | Form and API model |
| FR-09 | Multi-selection / type-scoped lists | [#33](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/33) | Completed | API option tests; live options check |
| FR-10 | Other/Add New immediate reuse | [#33](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/33) | Completed | API sharing tests |
| FR-11 | Cultural origin or unverified | [#34](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/34) | Not completed | API origin tests; live picker check open |
| FR-12 | Image upload/cover/reorder/caption | [#29](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29) | Not completed | API media tests and Chromium upload; physical-device check remains open |
| FR-13 | Incomplete drafts and required publication fields | [#29](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29) [#32](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/32) | Completed | API validation tests |
| FR-14 | Draft and direct Publish | [#32](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/32) | Completed | API lifecycle tests |
| FR-15 | Owner edits published/draft | [#32](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/32) | Completed | API ownership and edit tests |
| FR-16 | Soft delete | [#32](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/32) | Completed | API soft-delete tests |
| FR-17 | Explicit save, unsaved warning | [#29](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29) | Not completed | Earlier Chromium coverage |
| FR-18 | Random Explore infinite scroll | [#35](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/35) | Not completed | Explore implemented; full browser check open |
| FR-19 | Normal search all attributes | [#35](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/35) | Completed | API search tests |
| FR-20 | Combined AND advanced filters | [#35](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/35) | Completed | API combined-filter tests |
| FR-21 | Relevance/newest/oldest sorting | [#35](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/35) | Completed | API sorting coverage |
| FR-22 | Photo gallery/lightbox/credits | [#37](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/37) | Not completed | [Keyboard, swiping and photo credits](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/39) · [Live zoom example](https://indigenouscraft-swe573.onrender.com/?product=18) |
| FR-23 | Same-type Related Crafts max six | [#37](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/37) | Completed | [View More and API coverage](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/pull/79) |
| FR-24 | Private bookmarks/login modal | [#36](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/36) | Completed | [Private bookmarks and guest workflow](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/36) |
| FR-25 | Copy public link | [#36](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/36) | Completed | [Copy Link and public profile](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/pull/80) |
| FR-26 | Component-level craft details | [#47](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47) | Completed | [Owner draft round trip and public parts](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47) · [Live chess set](https://indigenouscraft-swe573.onrender.com/?product=18) |
| FR-27 | Separate photographed location | [#34](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/34) [#47](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47) | Completed | [Distinct coordinates in Chromium](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/pull/91) · [Live published example](https://indigenouscraft-swe573.onrender.com/?product=24) |
| FR-28 | Structured appearance and making information | [Craft examples](craft-examples.md) | Completed | API and Chromium save/reopen tests |
| FR-29 | Whole-craft or part-based description | [Craft design](craft-design.md) | Completed | API and Chromium mode tests |
| FR-30 | Separate photographed location and origin maps | [Craft design](craft-design.md) | Not completed | [Live maps and simulated lookup evidence](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/34). Signed-in provider check remains open. |
| FR-31 | Report-based moderation | [#46](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/46) | Completed | [Report and direct admin hide tests](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/pull/90) · [Live Swagger](https://indigenouscraft-swe573.onrender.com/docs) |
| FR-32 | Public comments and community stories | [#51](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/51) | Completed | [Implementation](../backend/contributions.py) · [Moderation tests](../backend/tests/test_moderation.py) · [Live Swagger](https://indigenouscraft-swe573.onrender.com/docs) |
| FR-33 | Ordered production steps | [#70](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/70) | Completed | [Editor](../frontend/src/CraftForm.jsx) · [Browser coverage](../tests/browser/test_mvp_browser.py) · [Live entry](https://indigenouscraft-swe573.onrender.com/) |

| NFR | Area | Status | Evidence |
| --- | --- | --- | --- |
| NFR-01 | Authorization | Completed | [Backend authorization tests](../backend/tests/test_auth_products.py) · [Admin checks](../backend/tests/test_moderation.py) · [Live Swagger](https://indigenouscraft-swe573.onrender.com/docs) |
| NFR-02 | Record and email visibility | Completed | [Privacy checks](../backend/tests/test_auth_products.py) · [Public catalog](https://indigenouscraft-swe573.onrender.com/api/v1/products). The requirement covers catalog and profile records. Known media URLs remain accessible. |
| NFR-03 | Responsive and keyboard controls | Not completed | [Mobile and keyboard evidence](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/39); broader screen coverage remains open. |
| NFR-04 | Accessible labels and captions | Not completed | [Explore and registration audit](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47137358754); full editor walkthrough remains open. |
| NFR-05 | Persistence and recovery | Not completed | [PostgreSQL tests](../backend/tests/test_postgres_migration.py) · [Migration and Docker CI](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47137358612); production restore rehearsal remains open. |
| NFR-06 | Stable Explore pagination | Completed | [Catalog tests](../backend/tests/test_catalog.py) · [Live catalog](https://indigenouscraft-swe573.onrender.com/api/v1/products) |
