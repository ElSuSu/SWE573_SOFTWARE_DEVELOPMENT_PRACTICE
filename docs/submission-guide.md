# IndigenousCraft submission guide

SWE573 Software Development Practice · Boğaziçi University · 3 December 2026

IndigenousCraft documents cultural crafts with photographs, stories, locations, materials, techniques and separate descriptions of each part. FastAPI serves the React build on Render and Neon PostgreSQL stores application records and uploaded images.

- [Live catalog](https://indigenouscraft-swe573.onrender.com/)
- [Multipart chess set](https://indigenouscraft-swe573.onrender.com/?product=18)
- [Craft with separate photographed location and cultural origin](https://indigenouscraft-swe573.onrender.com/?product=24)
- [Source revision verified on Render](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/commit/01a5a69a99375604e3dcb15f4338c2d41a72af11) · [Deployment](https://dashboard.render.com/web/srv-dc5g4861egvs73bqsn3g/deploys/dep-dc8ohi6k1f9s73fgjnj0)

## Demo order

| Time | What to show |
| --- | --- |
| 0:00–1:30 | Open Explore as a visitor. Search and combine product type with another filter. |
| 1:30–3:00 | Open the chess set. Show Board and Pieces, photo zoom and contributor profile. Use the figurine to show the two map locations. |
| 3:00–5:30 | In an isolated demo account, add a craft, type a custom value under Other and save an incomplete draft. Reopen it from My Products and explain which fields Publish requires. |
| 5:30–7:00 | Show how a second contributor can select a new option for its Product Type. Show the published detail and private bookmarks. |
| 7:00–8:30 | Show the moderation queue and the admin-only Hide craft control using a disposable record. Explain that previous references are stored and public access ends on confirmation. |
| 8:30–10:00 | Show the design documents and latest test results. Mention the open production checks below. |

Use the isolated browser captures for account and admin screens when presenting without a demo login. Use a photograph cleared for public display if you publish during the demo.

## Evidence and documents

| Deliverable | Link |
| --- | --- |
| Requirements and traceability | [Requirements](requirements.md) · [Traceability matrix](traceability-matrix.md) |
| Models and behavior | [Data model](data-model.md) · [Use cases and diagrams](craft-design.md) · [Implemented API](api-implemented.md) |
| Design and walkthrough | [Wireframes](ui-wireframes.md) · [Milestone report](milestone-demo-report.md) · [Detailed demo script](demo-script.md) |
| Application verification | [GitHub Actions](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47137358754) · [Browser captures](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47137358754/artifacts/15739064142) · [Accessibility report](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47137358754/artifacts/15740486028) |
| Deployment and reproducibility | [Development setup](development.md) · [Deployment instructions](postgresql-deployment.md) · [PostgreSQL and Docker build](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47137358612) |
| Documentation of AI assistance | [AI usage record](../AI_USAGE.md) |

The verified release passed 49 FastAPI tests, four Chromium scenarios and the Vite build. The API job skipped one integration test. The separate PostgreSQL migration and Docker workflow passed. The Explore and Register scans passed at both 390 px and 1280 px. See the linked runs for the exact scope.

## Course milestones

The project records the MVP Moodle upload and demo as completed, as reported by the project owner. The recorded course schedule lists the separate milestone review on **5 December at 23:59** and the final demo on **8 December**. [Schedule and MVP submission record](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/18)

## Outstanding before final delivery

- Confirm the required final artifacts, hosting rules and final submission location with the instructor. The backend runs in Python. Node builds the React frontend. [Course constraints](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/17)
- Configure a verified sender and complete a password reset using a real inbox. [Account recovery](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/31)
- Confirm publication rights and fill the missing photo sources. [Photo credit review](photo-credit-review.md)
- Retest physical-phone photo uploads and signed-in geocoding on the deployed site. [Uploads](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29) · [Map lookup](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/34)
- Track final submission and screenshot evidence in GitHub. [Submission checklist](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/28) · [Screenshots](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/41)


## Code freeze and final hand-in

Use the [final deliverables index](../deliverables/README.md) for the course deadlines, the Moodle fields and the API scenarios. The code freeze is on 6 December at 23:59 İstanbul time.

## Last 24 hours before the review

| Window | Acceptance work | Evidence |
| --- | --- | --- |
| First 4 hours | Run the instructor's cases when available. Start with sign-in, incomplete private draft, publish validation, photo handling, and reopening a multipart craft. Confirm the signed-out catalog shows the published record. | Record each actual result in the release checklist. |
| Hours 4–12 | Use two test users to verify ownership, private bookmarks and reuse of custom values within the same Product Type. Exercise admin hiding with a disposable craft. Resolve failures that prevent these flows. | [Main CI](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47176236362) covers these paths in isolated test data. |
| Hours 12–18 | Rehearse on Render. Confirm search, details, public share links, phone photo upload and signed-in location search. Test password reset when a verified sender is available. | On 4 December, a signed-out browser loaded the chess detail after the Render wake-up. Board and Pieces were visible and the photo viewer reached 150% zoom. |
| Last 6 hours | Re-run CI for any application patch, compare the deployed commit with the tested application revision, update the submission checklist and rehearse the 10-minute demo. | [Latest checked main CI](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47176236362) · [Migration and Docker](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/47176236723) · [GitHub backlog](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/13) |

The instructor's test cases are needed to verify any expectations beyond the documented SWE573 project test plan. Live reset email depends on a verified sender and inbox. Photo permissions require source or owner confirmation. The public catalog and isolated test fixtures are available for the rehearsal.
