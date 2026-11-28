# IndigenousCraft — Project Management Plan

> SWE573 Software Development Practice · Updated 28 November 2026
> This plan tracks verified progress. It is not proof that the application has been completed.

## Goal
Deliver a usable cultural-crafts information management MVP with a **Python (FastAPI) backend**, React frontend and persistent storage. The exact instructor deployment restrictions and final deadline need confirmation (#17).

## Scope baseline
- Product-centered model; initial Product Types: Kilim, Bowl, Bag, Necklace.
- Required inputs: Product Name, Product Type, Materials, Techniques, Production Process, Location, Images, Cultural Story.
- Draft/Publish; owner edit and soft delete; public browsing; search; private bookmarks; profiles.
- 1–10 images; single cultural-origin location; type-specific attributes and custom values.
- **Approved change 17 Nov:** newly added value is immediately reusable inside the **same Product Type and attribute** without pre-approval. Moderation is report-based with admin deletion of reported content, subject to MVP prioritization. Source documents were reconciled in #16; implementation remains open in #33.
- Deferred: Compare Crafts, comments, full moderation/admin UI until core MVP is stable.

## Proposed milestone structure
The following are **planned phases**, NOT claims that actual GitHub milestones have been created or their official names verified.

| Phase | Deliverable | Completion gate | Suggested issues |
| --- | --- | --- | --- |
| M1 Requirements & Design | Vision, FR/NFR, stories, ERD, mockups | Requirements reconciled with 17 Nov decision, gaps recorded | #3–#9, #12, #15, #16, #21, #24 |
| M2 Technical Foundation & UI | React/FastAPI starter, initial Home and Detail demos | Existing starter commits and prototype screenshots | #42, #43, #44 |
| M3 Core MVP Implementation | Persistence, auth, CRUD, form, options, location, search, profiles | Real end-to-end demo, no mock-only features | #29–#37 |
| M4 Verification & Release Prep | Tests, README, API specs, architecture, QA, licensing | Test evidence, reproducible instructions, documented limitations | #22, #23, #25, #26, #38–#41 |
| M5 Final Delivery | Demo, final checks, instructor submission | Final checklist complete and submission confirmed | #27, #28 |

**Due dates:** pending confirmation of instructor deadline; do not fabricate dates.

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

## Critical dependency order
1. #17 instructor architecture restrictions; #16 document correction; #14 MVP scope.
2. #24 data model sign-off and #23 API contract.
3. #30 persistence, #31 authentication, #32 CRUD, #33 reusable attributes.
4. #29 product form, #34 locations, #35 search, #36 profiles/bookmarks, #37 dynamic detail.
5. #38–#39 tests; #26 instructions; #27 demo and #28 final gate.

## Risk register — initial
| Risk | Level | Mitigation |
| --- | --- | --- |
| Instructor restrictions misunderstood | High | #17 capture exact statement and approved deployment path |
| Frontend is only a mock prototype | High | #29–#37 bind all user actions to FastAPI |
| Database and authentication not ready | High | #30–#32 before advanced UI polish |
| Contradictory option-sharing documentation | High | #16 correct requirements and ERD |
| Final deadline not established | High | #18 confirm date immediately |
| Maps/geocoding usage restrictions | Medium | #34 explicit search, attribution and usage limits |
| Image rights/provenance missing | Medium | #40 record and replace as needed |

## Weekly tracking checklist
- [ ] Triage new bugs/requests and assign issue owner, priority, dependencies and acceptance criteria.
- [ ] Move current active items into In Progress and record progress.
- [ ] Close only evidence-backed work.
- [ ] Reconcile requirements changes with issues and tests.
- [ ] Review risks, blockers, and final deliverables.

## Navigation
- [Issue backlog](../issues)
- [Project milestones](../milestones)
- [Current requirements](requirements.md)
- [Current data model](data-model.md)


## Progress snapshot — 28 November 2026 (later update)

**Completed documentation:** FR-10 change reconciliation (#16), user stories (#8, #21), FR-01–FR-25 traceability matrix (#15), QA test plan (#22), README update, draft API contract and backend design.

**Isolated draft implementation:** [PR #45](../pull/45) proposes SQLite catalogue and public read-only FastAPI endpoints, with four isolated local pytest checks passing on equivalent source. **Not merged to main**, not integrated into React, not production-ready. Issue #30 remains open.

**Next technical gates:** review/test and merge #45 only after local verification; implement authenticated write operations and complete schema, connect frontend, run full test plan. Board/milestone setup in GitHub Projects still requires UI/permissions not available to this integration.

**Evidence links:** [User stories](user-stories.md), [API contract](api-contract.md), [QA plan](test-plan.md), [traceability matrix](traceability-matrix.md).
