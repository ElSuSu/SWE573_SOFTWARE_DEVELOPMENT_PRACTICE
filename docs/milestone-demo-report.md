# IndigenousCraft — Pre-Final Milestone Report

> SWE573 Software Development Practice · Draft created 28 November 2026
> **Reporting scope:** code and documentation in the draft branch `feature/python-sqlite-catalog` / [PR #45](../pull/45). Not a public release, not yet merged into `main`.

## 1. Executive status

The IndigenousCraft project has progressed from static React mockups and a FastAPI starter to a connected relational MVP development branch. The domain model supports Product Type-based craft classification, structured reusable attribute values, user-contributed records and cultural-origin documentation. A functional Python API, React integration, and automated tests are in place, but final acceptance and deployment have **not** been completed.

## 2. Demonstrated development progress

| Workstream | Evidence in branch | State |
| --- | --- | --- |
| Requirements | FR-01–FR-25 and accepted 17 Nov option-sharing update | Documented |
| Data model | SQLite entities, dynamic attributes, product selections, users, images, bookmarks, reports | Implemented foundation; review pending |
| UI prototype | Explore gallery, Detail photos/lightbox | Implemented prototype |
| Real API integration | Python FastAPI catalogue + React API client | Draft-branch implementation |
| Authentication | Registration, login, logout, expiring bearer sessions, optional SMTP password reset | Draft-branch implementation |
| Product lifecycle | Owner create, full edit, private Draft, direct Publish, soft delete | Draft-branch implementation |
| Custom attributes | Product-type-specific values immediately reusable, no preapproval | Draft-branch implementation |
| Search | Typed text plus combined filters, sort and seeded Explore pagination | Draft-branch implementation |
| User flows | Bookmark, public profile, My Products, photo upload, place selection | Draft-branch implementation |
| Moderation | Report endpoint, admin queue, soft hide of product/value | Draft-branch implementation with automated tests; browser acceptance pending |
| Automated tests | pytest and GitHub Actions (FastAPI + Vite build) | Active; check final head |
| Deployment | Local only; instructor restrictions not fully confirmed | **Not completed** |

## 3. Selected customer-facing scenario

A contributor records a new Kilim, uploads a photograph, chooses origin and production fields, introduces missing "Pattern → Diamond Motif", saves as Draft then Publishes. A second account can find the option under Kilim but not under Bowl. The published record is searchable. An owner can edit or soft-delete. A report on inaccurate content can be reviewed without deleting historical referential links.

This scenario targets the instructor's highlighted priorities: extensible domain objects, dynamic attributes, integrity of delete/update, clear implementation status and a coherent narrative.

## 4. Decisions and justifications

- **Python FastAPI backend:** aligns with stated course constraint; Node.js is only used by Vite/React development tooling.
- **Relational SQLite:** low setup cost and sufficient for local MVP; production concurrent access/migrations may require PostgreSQL. Decision is reversible, not yet implemented.
- **Type-scoped dynamic attributes:** allows new structured fields/options without altering Product table for every new craft characteristic.
- **Direct option publishing:** requirement decision of 17 Nov. Main risk is inconsistent values and inappropriate submissions; type isolation, deduplication, reporting and admin deactivation reduce some risk, but a full governance workflow is still future work.
- **Soft delete and hide:** preserve historical relationships instead of blindly cascading deletions; public views filter hidden products/options.
- **API-backed search:** meets MVP filters without operating a separate Elasticsearch service; multilingual concept/QID mapping remains a possible later foundation.
- **Local privacy:** no plaintext passwords; public profile excludes email; draft products visible only to owner.

## 5. Verification and remaining risks

**Verification evidence must always reference a precise commit SHA.** GitHub Actions checks Python tests and frontend build, but a passing pipeline is not the same as a full browser acceptance test.

Open acceptance tasks:
- [ ] Verify final PR head has both CI jobs green.
- [ ] Run user journey in the actual browser from fresh installation with two fake accounts.
- [ ] Verify reporting and admin UI in a browser, and check the admin account is never promoted by normal registration.
- [ ] Confirm external geocoding works subject to provider policy and intermittent failures.
- [ ] Validate full image decoding and clean up orphan uploads; confirm image licensing.
- [ ] Add production-grade rate limits and complete schema migrations before public hosting.
- [ ] Resolve final instructor deployment restriction and due dates.
- [ ] Review remaining issues; close only evidence-backed implementation.
- [ ] Record session feedback below.

## 6. Feedback log (fill after presentation)

| Feedback source/date | Observation or requested change | Requirement/issue impact | Decision and priority | Follow-up evidence |
| --- | --- | --- | --- | --- |
| Instructor demo (pending) | Not yet received | TBD | TBD | TBD |

## 7. GitHub evidence

- [Draft Pull Request #45](../pull/45)
- [Project planning and risk register](project-management.md)
- [Data integrity and deletion decisions](data-integrity.md)
- [Requirements](requirements.md)
- [Conceptual data model](data-model.md)
- [Traceability matrix](traceability-matrix.md)
- [User stories](user-stories.md)
- [QA test plan](test-plan.md)
- [10-minute demo script](demo-script.md)
- [Development and reproduction guide](development.md)

**Submission status:** this report is a prepared draft. Do not mark as uploaded to the course LMS without an actual upload confirmation.
