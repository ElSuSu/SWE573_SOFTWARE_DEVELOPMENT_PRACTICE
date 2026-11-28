# IndigenousCraft — Architecture and Technology Decisions

> **Current deployment:** Render serves the React build and FastAPI from one origin. Neon PostgreSQL stores craft records and uploaded image bytes. The SQLite discussion below describes the original local MVP. See the [current data flow](craft-design.md#data-flow) and [deployment guide](postgresql-deployment.md).

> SWE573 · Prepared 28 November 2026 · Describes draft [PR #45](../pull/45), not a deployed product.

## 1. Component boundaries

```text
┌──────────────────────────────────────────────────────────┐
│ Browser: React/Vite frontend                            │
│ Explore, Craft Detail, form, auth, profiles, admin queue │
└───────────────────────┬──────────────────────────────────┘
                        │ HTTP JSON / multipart
                        ▼
┌──────────────────────────────────────────────────────────┐
│ Python FastAPI backend                                   │
│ auth.py      — identity / expiring bearer sessions      │
│ products.py  — owner CRUD, validation, lifecycle         │
│ catalog.py   — public read, search and related crafts    │
│ options.py   — type-scoped user-extensible vocabulary    │
│ media.py     — validated file upload and serving         │
│ bookmarks.py — user-private saved crafts                 │
│ profile.py   — public contributor and editable own data  │
│ moderation.py — reports and admin decisions              │
│ db.py        — SQLite schema, connection lifecycle       │
└───────────────────────┬──────────────────────────────────┘
                        ▼
┌──────────────────────────────────────────────────────────┐
│ SQLite data                                              │
│ Users, Sessions, Products, ProductType                   │
│ Images, Choices, AttributeDefinition/Option/Selection   │
│ Bookmarks, ModerationReports                             │
└──────────────────────────────────────────────────────────┘
```

**Separate file storage:** validated uploaded images are stored on local disk and referenced from records. Media retention/cleanup is not yet production-ready.

## 2. Domain object and association decisions

**Product is the primary object**, rather than "Craft Category" as the root classification. Every Product belongs to exactly one Product Type and cultural-origin location. Material, Technique and Production Process are multi-valued selections through join tables.

**Dynamic attributes:**
- Product Type (Kilim) -> Attribute Definition (Pattern) -> Attribute Options (Geometric, Diamond Motif).
- A selected Product references an Attribute Option.
- New options are immediately reusable within the **same Attribute Definition and Product Type**, not globally.
- Unique constraints and server-side checks prevent cross-type option selection.
- Admin hides an option via `is_active=0`; historical references are retained.

This is **flexible data modeling** without requiring a new `products` SQL column for each craft-specific attribute.

## 3. CRUD, transactions, and repository/Unit of Work choices

Current implementation uses one SQLite connection per FastAPI request via `get_db()`. Operations in `products.py` execute multiple SQL statements on that connection and explicitly `commit()` after the parent and child records have been saved; exceptions cause `rollback()`. This supplies a **basic transactional unit** for a product update.

**It does not implement a separate Repository Pattern or Unit of Work class.** Those patterns can be added if the application grows and query logic spreads across many services. The teaching point is about safe transaction boundaries, not claiming a pattern is present just because the phrase is fashionable.

Useful test: update Product and verify image/attribute associations are replaced consistently, rather than leaving stale children. More failure-injection tests and real migration tooling remain pending.

## 4. Security boundaries

- Public endpoints expose only published/non-deleted records. Drafts require authenticated ownership.
- Signup cannot assign `is_admin`. A local, explicitly enabled bootstrap command promotes an **existing** account; there is no public admin-grant route.
- Passwords use salted scrypt hashes; session tokens are random and stored as hashes, with expiry.
- Private bookmarks and personal profile email have dedicated protected routes.
- Report resolution requires the administrator role; hide operations update flags instead of hard deleting referenced data.
- No claim of production hardening: rate limits, secrets handling, account verification, request audit logs, and full penetration testing remain open.

## 5. Why the MVP does not require other services

| Alternative | Decision | Reason |
| --- | --- | --- |
| Django Admin | Not included | Backend already uses FastAPI; a minimal admin moderation UI/API is implemented instead. Migration to Django would be a separate architectural change. |
| PostgreSQL | Future option | More suitable for production concurrency/migrations; SQLite is simpler for repeatable local class demos. |
| Elasticsearch | Deferred | Current expected filters can be implemented with SQL. Full relevance/multilingual search may motivate it later. |
| Better Stack / external logs | Deferred | Useful at deployment scale; avoid extra operational services without an approved hosting plan. |
| Wikidata QIDs/localization | Future foundation | Useful to distinguish semantic concepts from language labels; not necessary to show core object model working this semester. |
| Full Leaflet picker | Not yet complete | Explicit Nominatim place lookup and OpenStreetMap map preview currently exist; full click-to-select UX is future work. |

## 6. Important product policy questions still open

- **Account deletion:** anonymize vs delete identity, retain cultural contributions vs remove, privacy implications.
- **Moderated options:** appeals, restoring hidden vocabulary, what to do when a product no longer has a visible material or technique.
- **Storage and retention:** photo cleanup, backups, legal rights and attribution.
- **Deployment:** Python backend requirement confirmed, exact hosting rules/Node development restrictions need instructor clarification.

## 7. Evidence and verification

- [Automated pytest and Vite CI](../.github/workflows/tests.yml)
- [API endpoint inventory](api-implemented.md)
- [Test matrix](test-plan.md)
- [Data integrity and deletion reasoning](data-integrity.md)
- [10-minute customer-facing demo](demo-script.md)

Final review must connect each finished requirement to a merged commit and passing acceptance test. This draft architecture doc is not proof that the final deployment exists.
