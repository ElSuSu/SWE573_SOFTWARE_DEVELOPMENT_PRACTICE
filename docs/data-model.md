# IndigenousCraft — Data Model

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

## Ownership and lifecycle

Users own products and use sessions to sign in. Bookmarks relate a user to a product. Reports store the reporter, subject, status and resolution metadata. Draft and published states are stored on the product, with a separate soft-delete flag. The [PostgreSQL schema](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/blob/feature/postgresql-migration/backend/postgres_schema.sql) lists the physical tables and constraints. See [FR-07, FR-11, FR-26 and FR-27](requirements.md) for form validation.
