# IndigenousCraft — 10-Minute Customer-Facing Demo Plan

> SWE573 · Presentation preparation · 28 November 2026
>
> This is a **demo plan**, not a claim that every browser flow has passed acceptance testing. This walkthrough was prepared for the MVP. Use the [final demo guide](submission-guide.md) for the 8 December in-person demo and the [deliverables index](../deliverables/README.md) for deadlines.

## Demo goal and story

**Scenario:** An artisan/researcher documents an Anatolian Kilim and introduces a missing product-specific pattern value. A different registered user should see this newly added option for Kilim, but not for Bowl. Published crafts can be discovered with search and filtered by origin/material/type.

**User value:** Cultural context, materials, production methods, photos and origin can be documented in structured form without creating a new database column for every new type of craft.

## Ten-minute talk track (user-facing first)

| Time | Live sequence | Message to customer | Proof to show |
| --- | --- | --- | --- |
| 0:00–1:00 | Open Explore | Find and understand crafts without an account | Search and visible published records |
| 1:00–2:00 | Open craft detail | Cultural Story, materials, techniques, process, photos and geographic origin are stored together | Detail screen/gallery |
| 2:00–3:00 | Register/login | Contributions have a creator and protected ownership | Account modal and signed-in navigation |
| 3:00–5:00 | Add Kilim | Fill 8 core input groups, select photo/cover, choose origin; Draft then Publish | Product form, My Products and public view |
| 5:00–6:30 | Other / Add New | Add a Pattern value e.g. "Diamond Motif" scoped to Kilim | Kilim attribute options |
| 6:30–7:30 | Second user | Newly added option appears for Kilim, not Bowl | Option lists and Product Types |
| 7:30–8:30 | Search/filter | Find the published craft by product type, material and location | Explore and Advanced Search |
| 8:30–9:15 | Edit/delete and bookmarks | Owners manage the record; other users' bookmarks follow public visibility | Owner controls and Saved Crafts |
| 9:15–10:00 | Transparent status | Summarize what works, current limitations and next milestone | Short status table |

### Story examples

- For a firsthand observation, use the contributor's photo of the Paxtakor platform mosaic. Explain what the photograph shows and credit the station reference for the historical context.
- For a family story, use a family object such as the miniature carriage. Identify which memories came from the contributor and which were shared by a relative.
- Label imagined examples, such as a fictional chess-set recollection, as fictional in the story basis. Keep any documented details and sources identifiable.

### Demo preparation checklist

- [ ] Run full Python tests on final PR head; link GitHub Actions run.
- [ ] Start both local servers, verify two test accounts with **non-sensitive fake credentials**.
- [ ] Check image upload and explicit Nominatim lookup; have a manually selected saved place ready for unreliable third-party geocoding.
- [ ] Test product creation/draft/publish before presenting; only demonstrate verified paths.
- [ ] Confirm newly added Pattern value persists when restarting the app.
- [ ] Test different Product Type does NOT see Kilim Pattern value.
- [ ] Test soft delete hides product while bookmark ownership remains intact in DB (bookmark no longer publicly displayed).
- [ ] Log in with an explicitly promoted admin and review a test report; confirm the ordinary account cannot access the report queue.
- [ ] Hide a test option and verify earlier product links persist while new users cannot select that option.
- [ ] Capture screenshots/video of verified interactions only, in case the demo network fails.
- [ ] Keep a short list of current limitations; never claim missing features were implemented.
- [ ] Upload the exact instructor-requested deliverable for the scheduled presentation.

## Why this scenario?

It demonstrates the **domain model**, not only appearance: object type -> dynamic attribute definition -> reusable option -> product selection. It also shows fundamental CRUD behavior, ownership rules, persistence, search and predictable deletion behavior. It is the scenario most directly aligned with the instructor's emphasis on a solid foundation and on making requirements explicit.

## Customer-facing status slide (update right before presentation)

| Capability | Evidence needed | Planned wording |
| --- | --- | --- |
| Public catalogue/search | Browser + API verification | Working only after acceptance test passes |
| Account and owner CRUD | End-to-end demo | Working only after acceptance test passes |
| Dynamic attributes | Cross-type, two-user test | Demonstrate both reuse and isolation |
| Location | Nominatim lookup + OSM preview | Foundation works; full Leaflet click picker is not yet complete |
| Moderation | API and Chromium CI results | Report submission, standard-user isolation and admin dismissal verified in CI |
| Localization | Optional model extension | Not implemented; potential Wikidata/QID path |
| Hosted demo | [Open the Render site](https://indigenouscraft-swe573.onrender.com/) | FastAPI and React run on Render with Neon PostgreSQL |

## Questions to prepare for

**Q: Where are data and photos stored?** The Render service uses Neon PostgreSQL for records and uploaded photo bytes. SQLite is available for local development.

**Q: Why not Elasticsearch?** Search requirements currently fit SQL-based filtering at MVP scale. Elasticsearch is not mandatory and would add operational dependencies. Re-evaluate based on scale, relevance and multilingual search requirements.

**Q: Can users add bad data?** Directly adding new values is an explicit, recorded scope decision. The risk is understood; report-based moderation and admin controls are needed before a broad public rollout. No perfect governance is claimed.

**Q: What happens if someone deletes a craft?** Owner soft deletion hides the craft from public discovery; the record remains in storage. Bookmarks referring to deleted crafts are no longer shown. This avoids accidentally erasing unrelated users' saved associations.

**Q: Why use React plus Python?** React renders the user interface and Node/Vite are development tools; Python FastAPI owns API and business logic. Deployment must follow instructor-approved constraints.

## Submission items

- GitHub repository/branch and latest tested commit SHA.
- User-facing demo notes or short screen recording with verified flows.
- Milestone deliverable/status note and linked issue evidence.
- Known limitations and precise changes requested during feedback.

See [Progress and Feedback Log](milestone-demo-report.md) and [Test Plan](test-plan.md).

## Public multipart example

Open the [published Bath Mitt](https://indigenouscraft-swe573.onrender.com/?product=8) as a visitor to show the existing Body and fingers, Ribbon, Flower decoration and Cuff sections. The signed-out production API returns all four. [Chromium CI](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46281556883) covers registration, upload, draft, publish, search, bookmarks and reporting through admin dismissal. Use local or CI test accounts for the demo's write operations.

## Chess Set walkthrough

Save an entry with Board and Pieces. Reopen the draft, compare both sets of selections, then check published detail in a signed-out session. Use the photo location separately from an unverified cultural origin. Track the result in [#47](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47).
