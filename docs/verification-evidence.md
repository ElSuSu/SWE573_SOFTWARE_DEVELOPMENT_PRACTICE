# IndigenousCraft — Automated Verification Evidence

## 2 December 2026 delivery verification

Tested application commit [56e3008](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/commit/56e3008). The production React build passed. The local backend suite had **46 passes and one PostgreSQL integration skip**. The two Chromium scenarios passed against an isolated SQLite database, including the conditional admin queue and dismissal steps. Geocoder responses in the browser tests were mocked.

| IndigenousCraft flow | Evidence |
| --- | --- |
| Account registration, sign-in and logout | Backend session tests and Chromium contributor journey |
| Private draft, reopen, publish and edit | Both Chromium journeys, including a draft copy of incomplete edits to a published craft |
| Published chess components and catalog filtering | Live read-only GETs returned 200 for the chess record with Board and Pieces and the Wood-filtered catalog |
| Craft reporting and administrative decision | Chromium covered report submission and admin dismissal. Backend covered duplicate submissions, hiding and authorization. An unauthenticated live queue request returned 401. |
| Password reset | Local tests with mocked mail checked a usable, single-use token and revocation of old sessions. The live reset request returned HTTP 503 with `Email service is not configured`. Delivery is pending in [#31](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/31). |

### Comparison with peer test scenarios

[Olcay Işık’s test plan, pp. 8–10](https://github.com/OlcayISIK/SWE573-SoftwareDevelopmentPratice/blob/main/docs/Indigenous_Crafts_Test_Plan_and_Results_v2.0.pdf) was used as a checklist. Its test scripts were designed for a different application. The table below records requirements-level comparisons and points to the IndigenousCraft evidence above.

| Peer cases | Comparison |
| --- | --- |
| TC-22 | The overlapping behaviour passed a targeted local exercise. The first craft report returned 201 and a repeated report on the same craft returned 409. |
| TC-04 | Token behaviour passed locally. Live email service is unavailable. |
| TC-01–03, 05, 07–08, 10, 12–13, 15–20 | Partial overlap in catalog browsing, authentication, publication, classification, photos, location, description and filtering. Additional expectations such as map-first browsing, email verification, session refresh, free-form color schemes, exact error codes or extra media vary across cases. |
| TC-23–25, 27, 29–32 | Partial overlap in moderation, bookmarks, profiles, mobile layout and community stories. Peer-specific merge, follow, notifications, public counts, layout and response expectations were outside this verification. |
| TC-06, 09, 11, 14, 21, 26 | The full requested behaviours are outside the current workflow. These include verification-gated publishing, a shared custom category with icon, multiple cultural origin pins, RGB-to-hex color entry, area search on the map and follow notifications. |
| TC-28, 33–35 | Full axe sweep, matching every documented API example, request logging details and query-count budgets were not verified in this run. |

## Current deployment

[Live demo](https://indigenouscraft-swe573.onrender.com/) · [PostgreSQL and Docker checks](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46167228501)

The PostgreSQL and Docker workflow covers the migration and photo persistence, plus component create/edit and search. The public homepage and options endpoints were checked on Render. The live signed-in draft and signed-out publication checks remain in [#47](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47).

## 29 November release checks

- [Application workflow](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46281556883) and [PostgreSQL workflow](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46281556862) passed on `88fcb95`. Chromium covered report submission, non-admin isolation, and admin dismissal in the test database.
- Signed-out Render API checks confirmed four components in [the Bath Mitt](https://indigenouscraft-swe573.onrender.com/?product=8), same-type recommendations for a bag, combined filters, and two Explore pages without duplicates.
- Browser acceptance on a physical phone, owner-session chess workflow, live SMTP, and live administrator role assignment remain open.

## Windows clean-source verification

Source snapshot: `c371c96`. Uvicorn served `/docs` with HTTP 200. React built after `npm ci`. Python ran 37 passing backend tests, with one PostgreSQL-specific case skipped in the local SQLite run. The local Chromium customer journey passed. A separate targeted rerun of the catalog option and moderation tests passed all eight cases.

## Earlier Chromium baseline


> SWE573 Software Development Practice · 28 November 2026
> This record identifies one **specific tested commit**, not an unqualified claim that future changes will also pass.

## Verified reference

- **Commit SHA:** `456e8547341ab63e84995796410af5fd21f3d9a9`
- **Historical browser-test branch:** `feature/python-sqlite-catalog`
- **Workflow:** [Test IndigenousCraft — GitHub Actions run #46158016613](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46158016613)
- **Result:** all three jobs completed successfully.

| Automated check | GitHub Actions result | Evidence |
| --- | --- | --- |
| FastAPI Python unit/integration tests | **25 passed**, 1 warning (4.97 s) | Job "FastAPI Python tests" |
| React production build | **Success** | Job "Vite frontend build" |
| Real Chromium customer journey | **1 passed** (4.26 s) | Job "Chromium customer journey" |
| Browser screenshot | Artifact `indigenouscraft-browser-smoke` | Uploaded by workflow, if artifact retention allows |

## What the Chromium test actually does

1. Opens real React UI in headless Chromium connected to running FastAPI.
2. Registers a contributor account.
3. Uploads a real decoded PNG photo.
4. Creates a new Kilim record, selecting Material, Technique and Production Process.
5. Adds a Product-Type-specific attribute `Pattern` with option `Diamond Motif`.
6. Selects a cultural-origin search result (**Nominatim response mocked** for test reliability).
7. Saves the complete craft as a private Draft.
8. Reopens the Draft and publishes it.
9. Searches the published record using the new attribute option text.
10. Logs out and registers a **second account**.
11. Checks that `Diamond Motif` appears for that user in the Kilim form.
12. Opens the published craft and saves it to the second user's private bookmarks.

Full source: [tests/browser/test_mvp_browser.py](../tests/browser/test_mvp_browser.py).

## What the API tests additionally prove

- Drafts, soft-deleted products and bookmarks are not publicly exposed.
- Owner authorization and rejection of cross-user modifications.
- Same-Type attribute reuse and cross-Type isolation.
- Publishing, image-child replacement, product soft deletion, preserved references and DB reopen.
- Transaction rollback when child record insertion fails.
- Real image decoder validation rejects corrupt files and size violations.
- Admin privileges are not granted through signup; report decisions cannot be performed by ordinary users.
- Report-based hiding deactivates options while keeping historical selections.
- Password reset token one-time use and session revocation (SMTP delivery mocked).

## Limits of this evidence

- This is a **headless Chromium** test, not an instructor-observed human usability evaluation.
- External Nominatim lookup is mocked; public map/provider availability not tested.
- Gmail/SMTP delivery, malicious file scanning, security hardening and deployed hosting are not tested.
- Browser test does not yet exercise admin UI or all responsive/accessibility states.
- Final presentation and LMS upload were **not** performed.
- The tested commit above predates later documentation updates; always check CI again on a new head.

## Reproduce locally

Follow [docs/development.md](development.md), start both servers, then:

```powershell
python -m pip install playwright
python -m playwright install chromium
python -m pytest tests/browser -q
```

For application unit/integration tests:

```powershell
python -m pytest backend/tests -q
```

Render deploys `main`. Earlier run links above identify the revisions tested at the time.
