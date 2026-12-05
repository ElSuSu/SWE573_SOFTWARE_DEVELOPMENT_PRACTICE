# IndigenousCraft — Data Model

## Current PostgreSQL model for components

```mermaid
erDiagram
    PRODUCT_TYPE ||--o{ PRODUCT : classifies
    USER ||--o{ PRODUCT : owns
    USER ||--o{ CRAFT_CONTRIBUTION : authors
    PRODUCT ||--o{ CRAFT_CONTRIBUTION : receives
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

Users own products and use sessions to sign in. Bookmarks relate a user to a product. Reports store the reporter, subject, status and resolution metadata. Draft and published states are stored on the product, with a separate soft-delete flag. The [PostgreSQL schema](../backend/postgres_schema.sql) lists the physical tables and constraints. See [FR-07, FR-11, FR-26 and FR-27](requirements.md) for form validation.

## Schema review

| Scope | Cardinality and storage |
| --- | --- |
| Accounts | A user can own multiple products and have multiple sessions and password-reset tokens. A product has one type. Ownership is nullable in the physical schema for legacy data. |
| Bookmarks | A user and a product connect through one bookmark row per pair. |
| Whole-craft description | Product descriptions hold structured appearance and measurements. Product choices and attribute selections connect a product to reusable options. |
| Components | A product can have multiple numbered parts. Component selections reference the parent using the product ID and part position together. |
| Community contributions | A published product can receive multiple comments and stories. Each contribution stores its author, type, body and soft-delete flag. |
| Moderation | A report references its reporter and optionally its resolver. Subject type and ID identify a product, a contribution, an attribute option or a choice option. The application validates the subject; the subject pair is not a database foreign key. One account may report each subject once. |
| Photos | Both engines store image references and metadata with products. Deployed PostgreSQL stores upload bytes in uploaded_images. Local SQLite mode uses the configured media directory. |

The ownership, bookmark, option and component relationships were checked against [PostgreSQL](../backend/postgres_schema.sql) and [SQLite](../backend/db.py). The [migration workflow](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46281556862) provides migration and persistence evidence.
