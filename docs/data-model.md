# IndigenousCraft — Initial Data Model (v1.1, Draft)

## Current PostgreSQL model for components

```mermaid
erDiagram
    PRODUCT_TYPE ||--o{ PRODUCT : classifies
    PRODUCT ||--o{ PRODUCT_PART : contains
    PRODUCT ||--o| PRODUCT_CONTEXT : records
    PRODUCT ||--o{ PRODUCT_IMAGE : has
    PRODUCT_PART ||--o{ PRODUCT_PART_CHOICE : selects
    CHOICE_OPTION ||--o{ PRODUCT_PART_CHOICE : supplies
    PRODUCT_PART ||--o{ PRODUCT_PART_ATTRIBUTE : selects
    ATTRIBUTE_OPTION ||--o{ PRODUCT_PART_ATTRIBUTE : supplies
    PRODUCT_TYPE ||--o{ ATTRIBUTE_DEFINITION : defines
    ATTRIBUTE_DEFINITION ||--o{ ATTRIBUTE_OPTION : offers
```

A component is stored in `product_parts` under the parent product, in display order. The part-choice and part-attribute tables reference existing catalog IDs. Whole-craft selections use their existing tables. `product_context` stores the optional photographed location. Cultural origin stays on `products`, with null coordinates when unverified. Uploaded bytes reside in `uploaded_images`; `product_images` stores the image URL, ordering and captions.

The conceptual MVP draft below records the earlier design.

> **SWE573 / Issue #9** — Conceptual data model for the Cultural Crafts Portal.
> This is a **design draft**, not an implemented database schema. It will evolve as requirements are refined.

## 1. Scope and design decisions

- **Product-first information model**: the central record is an individual cultural craft **Product**, rather than a craft discipline.
- Initial **sample Product Types**: **Kilim**, **Bowl**, **Bag**, and **Necklace**. These are not a complete taxonomy.
- Every Product must provide these eight **core inputs** in v1: **Product Name**, **Product Type**, **Materials**, **Techniques**, **Production Process**, **Location**, **Images**, and **Cultural Story**.
- A Product can have **multiple Materials**, **multiple Techniques**, **multiple Production Process selections**, and **multiple Images**. At least one of each is needed to satisfy the corresponding required core field.
- Product Types may have **type-specific attributes** with a small set of **predefined selectable options**.
- Each attribute's option list includes **Other / Add New**. When selected, the user can type a new value, which is stored as an immediately reusable `AttributeOption` **for the same Attribute Definition and Product Type**; the submitting Product references that option.
- **No administrator pre-approval** is required for new values. Report-based moderation may remove inappropriate entries; admin moderation implementation can be staged after the core MVP.
- Prefer a **small starting dataset** and extend the vocabulary later; do not attempt to enumerate every cultural craft or classification upfront.

## 2. Conceptual ER diagram

```mermaid
erDiagram
    USER ||--o{ PRODUCT : submits
    PRODUCT_TYPE ||--o{ PRODUCT : classifies
    LOCATION ||--o{ PRODUCT : origin_for
    PRODUCT ||--|{ PRODUCT_IMAGE : has

    PRODUCT ||--|{ PRODUCT_MATERIAL : contains
    MATERIAL ||--o{ PRODUCT_MATERIAL : used_in
    PRODUCT ||--|{ PRODUCT_TECHNIQUE : uses
    TECHNIQUE ||--o{ PRODUCT_TECHNIQUE : used_in
    PRODUCT ||--|{ PRODUCT_PROCESS_SELECTION : includes
    PRODUCTION_PROCESS_OPTION ||--o{ PRODUCT_PROCESS_SELECTION : chosen_in

    PRODUCT_TYPE ||--o{ ATTRIBUTE_DEFINITION : offers
    ATTRIBUTE_DEFINITION ||--o{ ATTRIBUTE_OPTION : contains
    PRODUCT ||--o{ PRODUCT_ATTRIBUTE_VALUE : has
    ATTRIBUTE_DEFINITION ||--o{ PRODUCT_ATTRIBUTE_VALUE : describes
    ATTRIBUTE_OPTION o|--o{ PRODUCT_ATTRIBUTE_VALUE : chosen_as

    USER {
        int id PK
    }
    PRODUCT {
        int id PK
        string status
        boolean is_deleted
        int user_id FK
        int product_type_id FK
        int location_id FK
        string name
        text cultural_story
    }
    PRODUCT_TYPE {
        int id PK
        string name
    }
    LOCATION {
        int id PK
        float latitude
        float longitude
        string place_name
        string country
        string region_or_city
    }
    PRODUCT_IMAGE {
        int id PK
        int product_id FK
        string image_reference
        int position
        boolean is_cover
        string caption
        string source_name
        string source_url
    }
    MATERIAL {
        int id PK
        string name
    }
    PRODUCT_MATERIAL {
        int product_id FK
        int material_id FK
    }
    PRODUCTION_PROCESS_OPTION {
        int id PK
        string name
    }
    PRODUCT_PROCESS_SELECTION {
        int product_id FK
        int production_process_option_id FK
    }
    TECHNIQUE {
        int id PK
        string name
    }
    PRODUCT_TECHNIQUE {
        int product_id FK
        int technique_id FK
    }
    ATTRIBUTE_DEFINITION {
        int id PK
        int product_type_id FK
        string name
    }
    ATTRIBUTE_OPTION {
        int id PK
        int attribute_definition_id FK
        string label
    }
    PRODUCT_ATTRIBUTE_VALUE {
        int id PK
        int product_id FK
        int attribute_definition_id FK
        int attribute_option_id FK
        string custom_value
    }
```

**Reading the diagram:** `PRODUCT_MATERIAL` and `PRODUCT_TECHNIQUE` are association entities for many-to-many choices. `PRODUCT_ATTRIBUTE_VALUE` captures a Product's attribute selection; a predefined option is referenced via `attribute_option_id`, while an **Other / Add New** entry creates or reuses a shared `ATTRIBUTE_OPTION` for that same attribute/Product Type immediately. The existing `custom_value` field in this conceptual draft is legacy and should not be the normal persistence path for accepted reusable options. The selected Attribute Definition must belong to the Product's Product Type, and a selected option must belong to that definition. These cross-record constraints will be enforced when implementing the backend.

## 3. Entities and responsibilities

| Entity | Purpose |
| --- | --- |
| `User` | Person submitting products (authentication details will be designed separately). |
| `Product` | Core record with name, Cultural Story, Draft/Published status, and soft-delete state. |
| `ProductType` | Broad object type; initial examples are Kilim, Bowl, Bag, Necklace. |
| `Material`, `ProductMaterial` | Reusable material options and the Product's multiple material selections. |
| `Technique`, `ProductTechnique` | Reusable type-filtered technique options and the Product's multiple technique selections. |
| `ProductionProcessOption`, `ProductProcessSelection` | Reusable selectable production activities; multiple selections with no required ordering. |
| `Location` | Geographical/cultural origin selected on a map. |
| `ProductImage` | 1–10 images per Product, order, designated cover, and optional captions and sources. |
| `AttributeDefinition` | Product-Type-specific characteristic, e.g. **Pattern** for **Kilim**. |
| `AttributeOption` | Predefined selectable value, e.g. **Geometric**, **Floral**, **Striped**. |
| `ProductAttributeValue` | Value chosen (or newly entered) for an attribute of one Product. |

## 4. Example: Kilim → Pattern

1. User selects **Product Type = Kilim**.
2. Form shows **Pattern** with selectable options **Geometric**, **Floral**, **Striped**, and **Other / Add New**.
3. If the user selects **Geometric**, save a reference to the existing `AttributeOption`.
4. If the user selects **Other / Add New** and types **Diamond Motif**, create a reusable `AttributeOption` for Kilim → Pattern (or reference it if already present); also store its selection on that Product. It **does** appear for the next Kilim submission.
5. **Immediately:** the new option appears under Kilim → Pattern with no approval step. It must **not** appear automatically for Bowl, Bag or Necklace. Problematic options may later be reported and removed by an administrator.

The predefined options in this example are **illustrative**, not a finalized taxonomy. Type-specific attributes are optional extensions; the eight common Product inputs are required for both drafts and published records. Only Product Name (single-line) and Cultural Story (long-form) allow ordinary free-text entry; the missing-option field is a targeted exception.

## 5. Location / geolocation decision

- Users will select a Product's **cultural/geographical origin** using an interactive map and optionally a place search.
- Proposed mapping stack: **Leaflet** in the React frontend, **OpenStreetMap** map data, and **Nominatim** for place lookup.
- Store **latitude**, **longitude**, **place name**, and **country / region / city when available**. Cultural origins may represent a broader place rather than the item's exact manufacturing address.
- For early development, use publicly available services **only within their usage policies** (including attribution and restrictions on public Nominatim usage). Search should be **explicitly submitted**, not autocomplete on each keystroke.
- Google Maps integration is **not required** for the initial version. No location integration has been implemented yet.

## 6. Requirements update (14 November 2026)

- Every Product has **one Product Type** and **one geographic-origin Location**.
- Both Draft and Published Products require all eight core inputs. Drafts are private, retained until deleted, and do not have a separate preview page. Published products can be edited but not unpublished.
- Products use **soft deletion** after user confirmation.
- Materials and Techniques are multiple-choice lists filtered by Product Type; Production Process is multiple-choice and unordered. Specific initial option sets remain illustrative.
- The Product name is a single-line text input; **Cultural Story is the only general-purpose free-text box**. The previously proposed Description and free-text Production Process fields are removed.
- Images (1–10) are selected from files, may be reordered, support a chosen cover, and may contain an optional caption, source name, and source URL.
- Full functional decisions are maintained in [Requirements v1](requirements.md).

## 7. Still open / later work

- [ ] Confirm this ER draft and decide details of the physical database schema.
- [ ] Define how image uploads and storage will work.
- [ ] Refine location handling for broad regions or uncertain cultural origins.
- [ ] Finalize which type-specific attributes are required, if any.
- [ ] Implement Product CRUD, form validation, and the frontend location picker.
- [ ] Design report-based moderation and administrator removal of inappropriate options; **do not require pre-approval** for newly added options.
- [ ] Normalize new option creation (trim, case-insensitive deduplication, per-attribute uniqueness) and enforce Product Type ownership server-side.
- [ ] Consider how fully new Attribute Definitions (not just new options) will be suggested in a later iteration.

**Status:** Draft — conceptual only; not yet implemented or validated against all client requirements.

## 8. Requirement change — 17 November 2026 (reconciled 28 November)

1. Selecting **Other / Add New** creates a reusable option immediately, scoped to the chosen Product Type and its attribute definition; no admin review gate.
2. Other users selecting that Product Type can see the new value at once. Values under different attributes/types remain isolated.
3. Reuse existing matching options rather than duplicating them. Validate and normalize server-side; conflict/reuse semantics are implementation decisions.
4. Moderation is **report-based**: users may report inappropriate data and an administrator may remove it. The report queue/UI is a separately tracked feature.
5. The current diagram remains **conceptual**; final physical constraints and moderation entity relationships require review before implementation.
