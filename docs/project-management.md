# IndigenousCraft — Project Management Plan

> SWE573 Software Development Practice · Updated 5 December 2026
> This plan tracks verified progress. It is not proof that the application has been completed.

## Goal
Deliver a usable cultural-crafts information management MVP with a **Python (FastAPI) backend**, React frontend and persistent storage. The confirmed final deadlines appear below. The Docker runtime uses Python.

## Current scope

[Live demo](https://indigenouscraft-swe573.onrender.com/) · [PostgreSQL and Docker checks](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46167228501)

The catalog supports families, product types and subtypes, drafts, direct publishing, owner edits and soft deletion, search, bookmarks, profiles and report-based moderation. [FR-26 and FR-27](requirements.md) add component details and a separate photographed location. See [catalog changes](craft-design.md#catalog-changes) for deciding when a new example needs a requirement.

## Proposed milestone structure
The following are **planned phases**, NOT claims that actual GitHub milestones have been created or their official names verified.

| Phase | Deliverable | Completion gate | Suggested issues |
| --- | --- | --- | --- |
| M1 Requirements & Design | Vision, FR/NFR, stories, ERD, mockups | Requirements reconciled with 17 Nov decision, gaps recorded | #3–#9, #12, #15, #16, #21, #24 |
| M2 Technical Foundation & UI | React/FastAPI starter, initial Home and Detail demos | Existing starter commits and prototype screenshots | #42, #43, #44 |
| M3 Core MVP Implementation | Persistence, auth, CRUD, form, options, location, search, profiles | Real end-to-end demo, no mock-only features | #29–#37 |
| M4 Verification & Release Prep | Tests, README, API specs, architecture, QA, licensing | Test evidence, reproducible instructions, documented limitations | #22, #23, #25, #26, #38–#41 |
| M5 Final Delivery | Demo, final checks, instructor submission | Final checklist complete and submission confirmed | #27, #28 |

**Course deadlines (İstanbul):** Milestone Review on 5 December at 23:59, code freeze on 6 December at 23:59, in-person demo on 8 December, report PDF on 11 December at 23:59, and signed bound copy on 15 December by 18:45. [Final deliverables](../deliverables/README.md) · [Course specification](https://moodle.bogazici.edu.tr/mod/page/view.php?id=1137108).

## Board policy
- **Todo**: defined but not started. Default for newly created implementation/PM tasks.
- **In Progress**: work started; issue comments link WIP evidence.
- **Review**: deliverable drafted, needs validation or testing.
- **Done**: verified objective, acceptance criteria satisfied and evidence linked; GitHub Issue closed as completed.
- **Deferred**: agreed out-of-scope work; avoid treating as Done.

GitHub Projects board itself needs setup/synchronization if available. Closing issues is not the same as moving a GitHub Projects status field to Done.

## Verified completion evidence
- #3 vision and scope — closed as initial baseline.
- #42 FastAPI/React scaffold — commit d2397e7.
- #43 sample Home Page prototype — commit 439e6ca.
- #44 Product Detail gallery/zoom prototype — commit 03a5489.
- Requirements v1 and draft ERD were committed, but related issues remain open until updated for new decisions.

## Decision log

| Recorded date | Decision | Impact | Status |
| --- | --- | --- | --- |
| 14 Nov 2026 | Classify by object type | Material and technique describe the object separately | Adopted, expanded with families and subtypes |
| 17 Nov 2026 | Reuse new choices immediately within their type and attribute | Contributors can select shared values; reports handle moderation | Implemented, FR-10 and FR-31 |
| 28 Nov 2026 | Save incomplete drafts and enforce core fields at publication | Owners can resume drafting; visitors see published records | Implemented, FR-13–FR-17 |
| 28 Nov 2026 | Describe by parts and record photo location separately | Captures component attributes and distinguishes the photographed site from origin | Implemented, FR-26–FR-30; live acceptance in #34 and #47 |
| 29 Nov 2026 | Use Python at runtime on Render | React is built at build time; Neon stores records and images | Deployed; course policy confirmation remains in #17 |
| 29 Nov 2026 | Exclude comments, comparison and purchasing from MVP | Delivery focuses on documentation and discovery | Out of scope |

## Critical dependency order
1. #17 instructor architecture restrictions; #16 document correction; #14 MVP scope.
2. #24 data model sign-off and #23 API contract.
3. #30 persistence, #31 authentication, #32 CRUD, #33 reusable attributes.
4. #29 product form, #34 locations, #35 search, #36 profiles/bookmarks, #37 dynamic detail.
5. #38–#39 tests; #26 instructions; #27 demo and #28 final gate.

## Risk register

| Risk | Likelihood | Impact | Owner | Mitigation and evidence |
| --- | --- | --- | --- | --- |
| Course runtime or hosting rule misunderstood | Medium | High | Project maintainer | Record the instructor's exact rule in #17. The architecture shows a Python runtime. |
| Unauthorized access or moderation | Medium | High | Backend maintainer | API role checks and the [two-account Chromium test](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46281556883). Verify production role assignment in #46. |
| Data or photo loss during deployment | Low | High | Deployment operator | Use PostgreSQL and check migration in [CI](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46281556862). Before a production migration, confirm a restorable backup and retain the previous app revision. |
| SMTP or map provider unavailable | Medium | Medium | Deployment operator | Test reset delivery in #31 and map selection in #34. Record unverified origin when the origin cannot be established. |
| Photo rights or attribution incomplete | Medium | Medium | Catalog contributor | Record provenance and permissions in #40. Use contributor-owned or permission-cleared media. |
| Mobile upload or multipart interaction fails | Medium | High | QA maintainer | Browser CI is available. Verify actual devices and the owner-session flow in #29, #39 and #47. |
| Course delivery delayed | Medium | High | Project maintainer | Track release gates and record the official deadline in #18 and submission in #28. |

## Weekly tracking checklist
- [ ] Triage new bugs/requests and assign issue owner, priority, dependencies and acceptance criteria.
- [ ] Move current active items into In Progress and record progress.
- [ ] Close only evidence-backed work.
- [ ] Reconcile requirements changes with issues and tests.
- [ ] Review risks, blockers, and final deliverables.

## Navigation
- [Issue backlog](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues)
- [Project milestones](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/milestones)
- [Current requirements](requirements.md)
- [Current data model](data-model.md)
