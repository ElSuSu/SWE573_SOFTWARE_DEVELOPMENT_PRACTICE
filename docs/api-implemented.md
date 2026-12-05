# IndigenousCraft — Implemented FastAPI Endpoints

Base URL: `https://indigenouscraft-swe573.onrender.com`. [OpenAPI UI](https://indigenouscraft-swe573.onrender.com/docs).

| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| GET | / | Public | React app on Render; welcome response in API-only local mode |
| GET | /docs | Public | FastAPI interactive OpenAPI docs |
| GET | /crafts | Public | Deprecated hardcoded demo API. Use `/api/v1/products`. |
| GET | /api/v1/product-types | Public | Product Types and catalog categories |
| POST | /api/v1/product-types | Login | Create a custom Product Type in a catalog category |
| GET | /api/v1/product-types/{type_id}/options | Public | Type-specific choices, attributes and suggested components |
| POST | /api/v1/product-types/{type_id}/choices | Login | Add Material, Technique or Process option |
| POST | /api/v1/product-types/{type_id}/attributes | Login | Create same-type Attribute Definition |
| POST | /api/v1/product-types/{type_id}/attributes/{attribute_id}/options | Login | Create immediately reusable attribute option |
| GET | /api/v1/catalog-colors | Public | Shared catalog color palette |
| GET | /api/v1/products | Public | Search/filter/sort published-only products |
| GET | /api/v1/products/{product_id} | Public | Published product details |
| GET | /api/v1/products/{product_id}/related | Public | Same-type related products, default 6, up to 7 for the View More check |
| POST | /api/v1/products | Login | Save a partial draft or publish a complete craft |
| GET | /api/v1/users/me/products | Owner | Own Draft and Published products |
| GET | /api/v1/users/me/products/{product_id} | Owner | Own product including Draft |
| PUT | /api/v1/users/me/products/{product_id} | Owner | Full replacement including components and photographed location |
| DELETE | /api/v1/users/me/products/{product_id} | Owner | Soft delete |
| POST | /api/v1/auth/register | Public | Create account with unique username/email |
| POST | /api/v1/auth/login | Public | Exchange credentials for expiring bearer token |
| POST | /api/v1/auth/logout | Login | Revoke active session |
| GET | /api/v1/auth/me | Login | Current session identity |
| POST | /api/v1/auth/password-reset/request | Public | One-time reset email through the configured HTTPS or SMTP transport |
| POST | /api/v1/auth/password-reset/confirm | Reset token | Change password, revoke sessions |
| POST | /api/v1/images | Login | JPG/PNG/WebP/HEIC upload, up to 25 MB input and 5 MB stored |
| GET | /media/{filename} | Public | Serve uploaded photo |
| GET | /api/v1/users/me/bookmarks | Login | Own saved published crafts |
| POST | /api/v1/users/me/bookmarks/{product_id} | Login | Save published craft |
| DELETE | /api/v1/users/me/bookmarks/{product_id} | Login | Unsave craft |
| GET | /api/v1/users/me | Login | Own profile including email |
| PATCH | /api/v1/users/me | Login | Update bio/avatar |
| GET | /api/v1/users/{user_id} | Public | Public profile with published crafts, no email |
| GET | /api/v1/products/{product_id}/contributions | Public | Paginated comments and community stories |
| POST | /api/v1/products/{product_id}/contributions | Login | Add a comment or story to a published craft |
| PUT | /api/v1/products/{product_id}/contributions/{contribution_id} | Author | Edit an active contribution |
| DELETE | /api/v1/products/{product_id}/contributions/{contribution_id} | Author | Soft-hide the author's contribution |
| POST | /api/v1/moderation/reports | Login | Report published craft content, a contribution or an active option |
| GET | /api/v1/moderation/reports | Admin | List reports |
| GET | /api/v1/moderation/summary | Admin | Moderation and account counts |
| POST | /api/v1/moderation/reports/{report_id}/resolve | Admin | Dismiss report or hide target |
| POST | /api/v1/moderation/products/{product_id}/hide | Admin | Soft-hide a published craft directly. Returns 204 on success. |

For authenticated write examples and JSON responses, see the [final API scenarios](../deliverables/api-scenarios.md).

## Filtering examples

```text
GET /api/v1/products?q=weaving
GET /api/v1/products?product_type=Kilim&location=Anatolia
GET /api/v1/products?material=Wool&technique=Weaving&sort=newest&limit=20&offset=0
```

- Query parameters: `q`, `product_type`, `location` (cultural origin), `photographed_at` (photo place name), `photo_pin` (`with_pin` or `without_pin`), `tag`, `material`, `technique`, `category`, `color`, `year_from`, `year_to`, `sort`, `seed`, `limit`, `offset`.
- Advanced filters combine with AND; text search matches multiple craft fields and selected options.
- `sort`: relevance, newest, oldest, explore; `limit`: 1–100.
- Draft and soft-deleted records must not leak through public lists, details, related or profile results.
- User ownership verified server-side using the login bearer token, never a client-supplied owner ID.
- Option reuse stays inside matching Product Type/attribute; public GET exposes accepted options immediately.

- Cultural origin and photographed location are separate, case-insensitive name filters that combine with other filters. Photo pin filtering considers only records with a known photo place name. A saved pin may represent an approximate location.
- Year bounds match records whose known production range overlaps the query, including shared boundary years. A record with a start year and no end year is treated as a single year. Unknown production dates remain visible without a year filter and are excluded when either bound is supplied.

## Operational limits

- Password-reset email requires a configured Resend sender or SMTP server. Live delivery verification remains open.
- The upload route validates MIME, signature, size and image decoding. Uploaded images are served by URL. Media URLs can be accessed directly if known, including for an unpublished record.
- Product-origin search and map preview use Nominatim and OpenStreetMap. Upload ownership and orphan-file cleanup remain areas for review.

## Tests

Run `python -m pytest backend/tests -q` from the repository root after `pip install -r backend/requirements.txt`. Tests live under `backend/tests`.

See [Development guide](development.md), [Test Plan](test-plan.md), [Requirements](requirements.md) and [Issue Backlog](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues).
