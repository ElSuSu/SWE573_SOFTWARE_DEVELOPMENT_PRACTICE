# IndigenousCraft — Proposed API Contract (FastAPI)

> This page documents the earlier MVP baseline. See the [current documentation](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/blob/feature/postgresql-migration/docs/api-implemented.md) and [craft design diagrams](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/blob/feature/postgresql-migration/docs/craft-design.md) for the deployed version.

> Design proposal, **not implemented endpoints**. Updated 28 November 2026.
> Actual existing backend only provides `GET /` and sample `GET /crafts` as of the latest inspected `backend/main.py`.

Base path proposed: `/api/v1`. Response fields and authentication mechanism require implementation review. All routes below are **planned**.

| Method | Route | Access | Purpose | Linked issue |
| --- | --- | --- | --- | --- |
| POST | /auth/register | Public | Create account | #31 |
| POST | /auth/login | Public | Authenticate | #31 |
| POST | /auth/logout | Authenticated | Terminate session | #31 |
| POST | /auth/password-reset/request | Public | Request time-limited token | #31 |
| POST | /auth/password-reset/confirm | Token holder | Set new password | #31 |
| GET | /users/me | Authenticated | Own profile | #36 |
| PATCH | /users/me | Owner | Edit own profile | #36 |
| GET | /users/{id} | Public | Public profile and published crafts | #36 |
| GET | /product-types | Public | Available product types | #33 |
| GET | /product-types/{id}/options | Public | Materials, techniques and attributes | #33 |
| POST | /product-types/{id}/attributes/{attribute_id}/options | Authenticated | Add immediately reusable same-type option | #33 |
| GET | /products | Public | Published crafts with query/filter/sort/pagination | #35 |
| GET | /products/{id} | Public/owner | Published detail; own draft only for owner | #32 |
| POST | /products | Authenticated | Create Draft or Published product | #32 |
| PATCH | /products/{id} | Owner | Edit allowed fields | #32 |
| DELETE | /products/{id} | Owner | Soft delete | #32 |
| GET | /users/me/products | Owner | Drafts/Published tabs | #36 |
| POST | /products/{id}/images | Owner | Upload validated craft images | #29 |
| PATCH | /products/{id}/images/reorder | Owner | Set order/cover metadata | #29 |
| GET | /products/{id}/related | Public | Up to six published same-type crafts | #37 |
| GET | /users/me/bookmarks | Owner | Private saved crafts | #36 |
| POST | /users/me/bookmarks/{product_id} | Owner | Save published product | #36 |
| DELETE | /users/me/bookmarks/{product_id} | Owner | Remove bookmark | #36 |
| GET | /locations/search | Public | Explicit cultural-origin lookup (rate limited) | #34 |

## Suggested payload — create product (illustrative only)
```json
{
  "name": "Example Kilim",
  "product_type_id": 1,
  "cultural_story": "Documented cultural context...",
  "material_ids": [1],
  "technique_ids": [1],
  "production_process_ids": [1],
  "attribute_option_ids": [1],
  "location": {"place_name": "Example region", "latitude": 0, "longitude": 0},
  "image_ids": [1],
  "status": "draft"
}
```

Notes:
- Draft and Published both require all eight core inputs. One Product Type and one Location; 1–10 Images.
- Image IDs above assume a staged upload workflow; exact upload transaction semantics are TBD.
- Normalized uniqueness/option reuse must be enforced within Product Type and Attribute Definition.
- Never trust owner IDs supplied by the client; derive from authenticated user.
- Public product queries exclude soft-deleted and Draft records; public product detail must not leak those records.
- Standard error cases to implement/test: 400 invalid request, 401 unauthenticated, 403 unauthorized, 404 non-visible/missing product, 409 duplicate conflict, 422 validation failure; exact assignment decided at implementation.
- Include cursor/page pagination, sort, no-duplicate Explore session semantics and search across confirmed structured fields.
- Treat this document as a review aid, not a claim of an existing running API.
