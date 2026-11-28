# IndigenousCraft — Implemented FastAPI Endpoints

> SWE573 · 28 November 2026 · Source: draft [PR #45](../pull/45) **feature branch**, not merged to main.
>
> These routes are present in the branch source. Local TestClient tests verify a subset; deployment has not occurred.

Base URL: `http://127.0.0.1:8000`.

| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| GET | / | Public | Health/welcome response |
| GET | /docs | Public | FastAPI interactive OpenAPI docs |
| GET | /crafts | Public | Legacy hardcoded demo API |
| GET | /api/v1/product-types | Public | Initial Product Types |
| GET | /api/v1/product-types/{type_id}/options | Public | Type-specific choices and attributes |
| POST | /api/v1/product-types/{type_id}/choices | Login | Add Material, Technique or Process option |
| POST | /api/v1/product-types/{type_id}/attributes | Login | Create same-type Attribute Definition |
| POST | /api/v1/product-types/{type_id}/attributes/{attribute_id}/options | Login | Create immediately reusable attribute option |
| GET | /api/v1/products | Public | Search/filter/sort published-only products |
| GET | /api/v1/products/{product_id} | Public | Published product details |
| GET | /api/v1/products/{product_id}/related | Public | Same-type related products, max 6 |
| POST | /api/v1/products | Login | Create complete Draft/Published Product |
| GET | /api/v1/users/me/products | Owner | Own Draft and Published products |
| GET | /api/v1/users/me/products/{product_id} | Owner | Own product including Draft |
| PUT | /api/v1/users/me/products/{product_id} | Owner | Full replacement with validation |
| DELETE | /api/v1/users/me/products/{product_id} | Owner | Soft delete |
| POST | /api/v1/auth/register | Public | Create account with unique username/email |
| POST | /api/v1/auth/login | Public | Exchange credentials for expiring bearer token |
| POST | /api/v1/auth/logout | Login | Revoke active session |
| GET | /api/v1/auth/me | Login | Current session identity |
| POST | /api/v1/auth/password-reset/request | Public | SMTP-configured one-time reset email |
| POST | /api/v1/auth/password-reset/confirm | Reset token | Change password, revoke sessions |
| POST | /api/v1/images | Login | JPG/PNG/WebP upload, max 5 MB |
| GET | /media/{filename} | Public | Serve uploaded photo |
| GET | /api/v1/users/me/bookmarks | Login | Own saved published crafts |
| POST | /api/v1/users/me/bookmarks/{product_id} | Login | Save published craft |
| DELETE | /api/v1/users/me/bookmarks/{product_id} | Login | Unsave craft |
| GET | /api/v1/users/me | Login | Own profile including email |
| PATCH | /api/v1/users/me | Login | Update bio/avatar |
| GET | /api/v1/users/{user_id} | Public | Public profile with published crafts, no email |

## Filtering examples

```text
GET /api/v1/products?q=weaving
GET /api/v1/products?product_type=Kilim&location=Anatolia
GET /api/v1/products?material=Wool&technique=Weaving&sort=newest&limit=20&offset=0
```

- Advanced filters combine with AND; text search matches multiple craft fields and selected options.
- `sort`: relevance, newest, oldest; `limit`: 1–100.
- Draft and soft-deleted records must not leak through public lists, details, related or profile results.
- User ownership verified server-side using the login bearer token, never a client-supplied owner ID.
- Option reuse stays inside matching Product Type/attribute; public GET exposes accepted options immediately.

## Known API gaps / risks

- Client-requested comparison and comments deliberately excluded.
- Missing moderation report queue/admin controls; report-based approach is documented only.
- Exact JWT/cookie deployment strategy not finalized; MVP uses hashed bearer-session table.
- Password reset requires SMTP configuration. Avoid committing credentials.
- Upload content checks are only MIME/signature/size, not full decoder verification, malware scan or orphan cleanup.
- SQLite migrations and concurrent-write behavior need hardening before public deployment.
- Real geographical accuracy and map provider usage need further QA.
- Backend API is written in **Python**. JavaScript/Node.js are only for the React/Vite frontend toolchain.

## Tests

Run `python -m pytest backend/tests -q` from the repository root after `pip install -r backend/requirements.txt`. Tests live under `backend/tests`.

See [Development Guide](development.md), [Test Plan](test-plan.md), [Requirements](requirements.md) and [Issue Backlog](../issues).
