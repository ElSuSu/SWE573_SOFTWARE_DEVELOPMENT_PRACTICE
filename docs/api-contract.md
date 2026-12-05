# Craft API contract

[Live demo](https://indigenouscraft-swe573.onrender.com/) · [PostgreSQL and Docker checks](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46167228501)

See the [endpoint inventory](api-implemented.md) for access rules and the [live OpenAPI documentation](https://indigenouscraft-swe573.onrender.com/docs) for request and response schemas.

## Create and edit

Use `POST /api/v1/products` to create a craft and `PUT /api/v1/users/me/products/{id}` to replace an owned craft. Both requests require a bearer token. Create and edit use the same payload. Drafts can omit fields required for publication.

| Field | Contract |
|---|---|
| `product_type_id` | One Product Type. Load its choices, attributes and part suggestions from `GET /api/v1/product-types/{id}/options`. |
| `location` | Cultural origin. When unverified, use `Unknown / Unverified` for `place_name` and null coordinates. |
| `photographed_at` | Place name for the photograph. Drafts can omit it. The editor requires it when publishing with a description mode. |
| `photo_latitude`, `photo_longitude` | Optional coordinates for the photographed place. Supply both coordinates together with the place name. |
| `description_mode` | `whole` for a whole-craft description or `parts` for a part-based description. |
| `parts` | Optional list of up to 20 named components. A component accepts `material_ids`, `technique_ids`, `production_process_ids` and `attribute_option_ids`. Names must be unique in a craft. |
| `images`, `cover_index` | Up to ten image references with optional captions and sources, and a zero-based cover index. Publishing requires at least one image. |
| `status` | `draft` or `published`. The owner can publish a draft and edit a published record. Saving a draft copy creates a new private craft. |

On publication, each required material, technique and production-process group must contain a selection on the craft or at least one component. Option IDs must be valid for the product type and their selection group. Public read responses return display values. The owner edit response also includes selection IDs.

[Requirements](requirements.md) · [Use cases](craft-design.md)
