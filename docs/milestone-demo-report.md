# IndigenousCraft milestone demo report

[Live demo](https://indigenouscraft-swe573.onrender.com/) · [PostgreSQL and Docker checks](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46167228501)

The project uses FastAPI, React and PostgreSQL. The SQLite import preserved the existing account, session and catalog entries. Uploads now use PostgreSQL on Render. The form loads type-specific choices and supports multiple named components in one craft record.

[Final submission guide](submission-guide.md) links the latest tested release, screenshot archive and instructor walkthrough.

## Release verification, 3 December 2026

The [tested main revision](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/commit/70b968e52810bd6753b311d108fdbd0e34327821) passed the [FastAPI, Chromium and React build jobs](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46990528884) and the [PostgreSQL migration and Docker workflow](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46990528970).

| Walkthrough | What was verified |
|---|---|
| Custom product types | At 390 × 844, a contributor added a type under Personal care and under Other. Both incomplete drafts reopened with the chosen type. The Other draft also retained the custom category name. Publication required photos. |
| Account dialog | Keyboard activation opened registration. Escape closed the dialog and returned focus to Register. |
| Maps on the public site | The [published figurine](https://indigenouscraft-swe573.onrender.com/?product=24) showed two distinct OpenStreetMap tile views and markers for Istanbul and Uzbekistan. Live form lookup is tracked in [#34](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/34). |
| Account recovery | HTTPS delivery is implemented. Real inbox delivery and password replacement remain open in [#31](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/31). |

The [screenshot archive](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46990528884/artifacts/15662179284) contains Explore, the multipart editor, a published craft and the moderation queue from the isolated Chromium run. The [wireframes and design review](ui-wireframes.md) compare the original sketches with these flows. Physical-phone uploads remain open in [#29](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29).

The [production archive](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47040404839/artifacts/15688252377) contains signed-out Explore and published chess screenshots, plus the photo credit inventory. The live review counted 144 photographs across 41 published crafts. The [photo credit review](photo-credit-review.md) lists the 19 crafts and exact gallery positions for all 105 photographs missing both fields. [Photo permissions](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/40) remain under review. Sources that are named still require permission verification.

The [form retry regression](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47040269314) verified that a failed custom attribute request retains the contributor's text for a successful second attempt.

## Accessibility verification

The [main release checks](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47042508606) include an axe-core audit of Explore and Register at 390 px and 1280 px. All four checks passed under the selected WCAG 2.0/2.1 A and AA rules after the Explore text contrast rose from 4.41:1 to 5.85:1. The broader accessibility review remains in [#39](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/39).

## Evidence and remaining work

| Area | Evidence or remaining check |
|---|---|
| Deployment | Public homepage and type-option endpoints were checked on Render. |
| Data migration and build | GitHub Actions exercised SQLite import into PostgreSQL, retained uploads and built the Docker image. |
| Component details and photo location | API tests cover independent selections, editing, search and unverified origin. |
| Live craft walkthrough | [#47](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47) records the verified multipart chess walkthrough. |
| Delivery | Confirm course constraints, photo rights and final release checks in [#17](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/17), [#40](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/40) and [#28](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/28). |

[Demo script](demo-script.md) · [Test plan](test-plan.md)
