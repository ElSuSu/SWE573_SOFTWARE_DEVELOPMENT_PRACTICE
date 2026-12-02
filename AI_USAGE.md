# AI use since Milestone 1 — IndigenousCraft

| Tool and task | Level of reliance | Validation, changes and limits |
| --- | --- | --- |
| ChatGPT / Codex: discuss classification and form design using a bath mitt, chess sets and household objects | Iterative design assistance | The project owner specified separate photograph location and cultural origin, structured choices, and a choice between whole-object and component descriptions. The examples and resulting decisions are recorded in [craft design](docs/craft-design.md). |
| ChatGPT / Codex: implementation and troubleshooting assistance for the portal, including registration and image handling | Substantial assistance with diagnosis and changes | Compare the changes and tests at commits 410bbd2, b7117ec, a72573a and ca1daa0. User-supplied screenshots establish the original symptoms. Synthetic images exercise decoding but do not establish that the same iPhone upload succeeded after deployment. |
| ChatGPT / Codex: milestone evidence, report drafting and browser-test correction | Generated first drafts and edited the test | Source files, existing CI runs and deployment revision were checked. The admin assertion now reads the isolated test database count instead of assuming two accounts. A release or successful user retest must be independently evidenced. |
| OpenAI Codex: implement community comments and personal stories for issue #51 | Substantial implementation assistance | Drafted API, web UI, schema upgrades and integration tests for ownership and moderation. Deployment verification is tracked in the pull request. |
| OpenAI Codex: implement report limits and atomic administration decisions for #67 | Substantial implementation assistance | Drafted SQL and API changes plus SQLite and PostgreSQL integration coverage for concurrent submissions and decisions. |
| OpenAI Codex: review peer demo feedback for #50 and extend the browser photo-state check | Drafting and implementation assistance | Compared the notes with the current code and added a Chromium assertion. The test models a mixed upload batch with a synthetic unreadable HEIC. |
| OpenAI Codex: implement ordered production steps for #70 | Substantial implementation assistance | Drafted the API model, editor, public display and tests covering draft, publish, display and ownership. |
| OpenAI Codex: fix keyboard focus after closing the photo viewer for #39 | Implementation assistance | Added a Chromium regression assertion for pressing Escape and restoring focus to the photo button. |
| OpenAI Codex: reorganize public craft detail | Implementation assistance | Reworked the gallery and detail hierarchy and updated the browser scenario for the Locations disclosure. |
| OpenAI Codex: add a custom label for the Other category | Implementation assistance | Drafted form, API validation and a persistence regression test. |
| OpenAI Codex: add category-scoped product type creation | Implementation assistance | Drafted the form, API, storage migration and category filter regression check. |
| OpenAI Codex: enable saving edits to published crafts as private draft copies | Implementation assistance | Updated the editor and added a browser regression for an incomplete copy. |
| OpenAI Codex: add explanations to Other options | Implementation assistance | Drafted craft and part fields and a persistence regression test. |
| OpenAI Codex: compare peer scenarios and verify delivery flows | Test execution and documentation assistance | Compared Olcay Işık’s published plan to IndigenousCraft and ran the local suites and live smoke checks recorded in the verification evidence. |
| OpenAI Codex: complete Related Crafts navigation and verify the Render email constraint | Implementation and documentation assistance | Added a catalog regression test and checked Render’s published SMTP policy. |

This retrospective covers uses identifiable from the project conversation and repository. The contributor should reconcile it with her Milestone 1 log and any work completed outside this conversation before submission. Credits and licences for external images and data require separate source records.
