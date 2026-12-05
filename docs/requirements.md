# IndigenousCraft — Requirements v1.3

> SWE573 Cultural Crafts Portal · Requirements elicitation record · Updated 5 December 2026 (baseline 14 November 2026)
> Requirements for IndigenousCraft. See [implemented API routes](api-implemented.md) and [craft classification](craft-classification.md).

## Purpose and scope

IndigenousCraft is a **product-centered cultural crafts information management system**. It focuses on documenting, exploring, and finding cultural craft products through structured information and photography. The release groups Product Types into families, with subtypes and suggested components where applicable.

The catalog uses one Product Type per craft. Families, subtypes and part suggestions are described in [craft classification](craft-classification.md).

## Functional requirements

### Registration, access, and profiles

| ID | Requirement |
| --- | --- |
| FR-01 | Visitors can view published products and public profiles and use basic and advanced search without logging in. |
| FR-02 | Users can sign up with a unique username, unique email, and password; log in via email/password; and log out. |
| FR-03 | A user can request a time-limited, single-use password-reset link by email. |
| FR-04 | The public profile shows username, optional profile picture, optional bio, and published products. Missing pictures use the first letter of the username. The owner can upload or remove a profile photo from the profile editor. |
| FR-05 | An account owner can edit their profile and manage products privately in **My Products**, with separate Drafts and Published tabs. |

### Product content and creation

| ID | Requirement |
| --- | --- |
| FR-06 | A registered user can create a Product via a single-page form. The form has two sections: Identity and location, then Describe the craft. The first section shows the same fields for every Product Type. Expand Parts, Appearance and measurements, Materials and making, or Cultural story to enter the relevant details. |
| FR-07 | A craft has one Product Type, a name, at least one image, an origin declaration, and selections for materials, techniques and production process. Whole-craft publication also requires a Cultural Story. Each required selection group can be satisfied on the craft, on one or more components, or both. |
| FR-08 | Cultural Story is the craft narrative. Contributors can also enter titles and explanations for ordered production steps. Product Name, custom component name and Photographed At are short identifiers. Materials, techniques, process categories, colors, surface textures, tools and category attributes use catalog options. Measurements use numbers and a unit. |
| FR-09 | Materials, Techniques, and Production Process permit multiple selected options. Materials and Techniques display options relevant to the selected Product Type. Production Process categories are unordered. Ordered production steps are recorded independently (FR-33). |
| FR-10 | Type-specific attributes (e.g., Kilim → Pattern) have small predefined option lists. The form provides **Other / Add New** for adding a missing option. The new value is saved with the Product and is immediately available as a selectable option **within the same Product Type and attribute** for later submissions, without administrator pre-approval. It must not appear under other Product Types or unrelated attributes. |
| FR-11 | The user can select a cultural origin through Nominatim place search with an OpenStreetMap preview or mark the origin unverified. An unverified origin has no coordinates. |
| FR-12 | A published Product contains **1–10 images**. A draft can have zero images. Users choose files for upload, select a cover image, reorder images after upload, remove/replace images, and optionally attach a caption, source name, and source URL to each image. |
| FR-13 | Publishing requires complete core fields. A draft may contain only the selected type and whatever the creator has entered. Components are required only when the contributor chooses to describe by parts. |
| FR-14 | Users can **Save as Draft** or **Publish**. Save as Draft retains incomplete entries. Publish occurs immediately without confirmation or admin approval. Drafts remain private and are retained indefinitely until the user deletes them. |
| FR-15 | Users can edit their own Draft or Published Products. Saving a published update makes it public. Saving a draft copy creates a separate private record and leaves the published record available. |
| FR-16 | Users can delete their own products after a confirmation dialog. Deletion is **soft delete**: the product remains in storage but disappears from public and active user views. Self-service restore is outside v1. |
| FR-17 | Product forms save **only on explicit Save as Draft / Publish**. Unsaved edits trigger a warning when leaving. There is no autosave and no special Draft preview page. |

### Browsing, search, and sharing

| ID | Requirement |
| --- | --- |
| FR-18 | Homepage shows a responsive card grid of published Products with a randomized **Explore** order, clickable cards, and **infinite scroll**, without repeating items within a browsing session. |
| FR-19 | Basic search includes craft names, cultural stories, product types, cultural origins, photographed locations, component names, choice labels and attribute values. |
| FR-20 | Advanced Search supports multiple selected criteria and displays products matching **all specified criteria**; blank criteria do not restrict results. Users are not shown AND/OR controls. |
| FR-21 | Search results default to **Most Relevant**, with a compact **Sort By** menu offering Newest First and Oldest First. |
| FR-22 | Product Detail has a large image with horizontal carousel controls/swiping, clickable thumbnails below, and a click-to-enlarge **lightbox**. Available captions/source details appear beneath the image in the detail view and lightbox. |
| FR-23 | **Related Crafts** shows up to **six** other published Products of the **same Product Type**, with View More if additional results exist; hide the section if no matches exist. |
| FR-24 | Registered users can privately bookmark published products, view **Saved Crafts**, and remove saved items. For a visitor, Save triggers an in-page login modal; after successful login the Save action completes. |
| FR-25 | Published Product Detail includes **Copy Link**. Draft and soft-deleted Product links are not public. |
| FR-26 | A registered user can add and edit multiple named components within a single craft record. Each component can have its own materials, techniques, production steps and applicable attributes. Component names must be distinct within the craft and selections must follow the Product Type rules. Components are retained in drafts and displayed separately on published crafts. Adding components is optional. See [#47](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47). |
| FR-27 | A user can record where the craft was photographed independently of its cultural origin. Photographed At is required to publish through the editor, optional for a draft, and searchable by name. A pinned photographed location has its own coordinates and does not affect the cultural-origin filter. |
| FR-30 | Contributors can pin a photographed location separately from cultural origin. Published craft pages show a labeled embedded map for each site with saved coordinates. |
| FR-29 | Contributors choose a whole-craft description or a description by parts. In part mode, the public craft page assembles named part descriptions under one craft without requiring a second description or cultural story. |
| FR-28 | Contributors can describe the whole craft and each named component with colors, 2D or 3D form, measurements with a unit, surface textures, tools, and categorized making steps. These optional details are saved with drafts and displayed on published entries. |

### Report-based moderation

| ID | Requirement |
| --- | --- |
| FR-31 | Signed-in users can report published crafts. Administrators review and dismiss reports or hide the reported content. Reported catalog options can be deactivated while existing craft references are retained. Option reporting is available through the API. Administrators can also hide a published craft directly from its detail page after confirming the action. |

### Post-MVP contributions and documentation

| ID | Requirement |
| --- | --- |
| FR-32 | Signed-in users can post comments or community stories on published crafts and edit or remove their own contributions. Visitors can read public contributions. Users can report another author's contribution for moderation. |
| FR-33 | Contributors can record ordered production steps with a title and explanation. Drafts retain incomplete steps. Publication requires both values for each supplied step. |

### Explicitly deferred / out of scope

- **Pre-approval of newly proposed attribute values:** **not required**. Reusable options are immediately visible within their Product Type/attribute (17 November decision).
- **Compare Crafts:** conceptual direction recorded as up to **two** products of any types; detailed flow/implementation is deferred.
- No dedicated social sharing menu; Copy Link only.
- Purchasing and payments are outside the catalog scope.

## Initial implementation defaults (proposed, not yet client-confirmed)

| Topic | Initial choice |
| --- | --- |
| Accepted image formats | JPG, PNG, WebP, HEIC/HEIF |
| Maximum image file size | 25 MB per upload, 5 MB after processing |
| Default cover photo | First uploaded, changeable |
| Product Name length | 100 characters max |
| Cultural Story length | 5,000 characters max |
| Bio length | 300 characters max |
| Username | 3–30 characters |
| Password | Minimum 8 characters (additional security checks during implementation) |
| Homepage loading batch | 20 products per batch |
| Search comparison | Case-insensitive |
| Form errors | Field-specific English error text |
| Post-save feedback | Brief success message |

These defaults may be revised after initial implementation/testing.

## User interface outline

- **Home**: search, Advanced Search, randomized card grid, infinite scroll, account entry.
- **Add / Edit Product**: select-file images first; Product Name, Product Type, product-specific multi-selections and Other/Add New; map selection; one Cultural Story text area; Save as Draft/Publish.
- **Product Detail**: large gallery + thumbnails + lightbox; structured fields, cultural story, visible available source credits, related products, bookmark, copy link.
- **Public Profile**: username, optional picture/bio, published products.
- **My Products**: Draft and Published tabs.
- **Saved Crafts**: private bookmarks.
- **Authentication**: sign up, login modal where appropriate, password reset.

## Change log

- **5 December 2026 — Final reconciliation:** recorded post-MVP contributions and ordered production steps, clarified draft image rules and draft copies, and matched the Explore layout to the shipped card grid. The original MVP decisions remain in the milestone report.

- **30 November 2026 — FR-28 to FR-30:** Recording appearance at component level preserves material and technique differences. Contributors can describe the parts once and separately locate the photograph and the cultural origin. See the [milestone evidence](../reports/m2_susam.md).

- **28 November 2026:** Added FR-26 for component-level craft descriptions and FR-27 for photographed location. Updated core-field validation and the unverified-origin path.

- **17 November 2026 — FR-10 revised:** user-added options are immediately reusable under the **same Product Type and attribute**; no administrator pre-approval. Report-based moderation and admin removal replace approval gating. This supersedes earlier product-only storage/approval notes.
- **28 November 2026 — Documentation reconciliation:** clarified scope and recorded the approved behavior. See the implementation links and open acceptance checks below.

## Open design/implementation questions

- Specific initial selectable values for each Product Type and field.
- Detailed ordering and presentation of structured attributes.
- How to handle location precision for historical or broad cultural origins.

## Release acceptance

- [Form and photo upload #29](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/29) and [multipart craft #47](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47).
- [Search and browse #35](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/35), [locations #34](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/34), and [moderation #46](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/46).
- [Traceability matrix](traceability-matrix.md) and [verification evidence](verification-evidence.md).

## Non-functional requirements

| ID | Requirement | Verification |
| --- | --- | --- |
| NFR-01 | Craft edits and private drafts require owner authorization. Moderation decisions require an administrator. | Backend permission tests and Chromium report flow (#46). |
| NFR-02 | Public catalog, detail, profile and related-craft results exclude drafts and soft-deleted records. Public profiles omit email addresses. | Backend visibility tests. Media URLs are public when known. |
| NFR-03 | At desktop and mobile viewport widths, primary tasks remain usable without horizontal page scrolling. Interactive controls are keyboard reachable and visibly focused. | Responsive and keyboard review (#39). |
| NFR-04 | The gallery and editor expose accessible labels for interactive controls. Image captions remain visible where supplied. | Keyboard and accessibility review (#39). |
| NFR-05 | Production records and photo bytes persist across process replacement. A proposed migration must include a recovery path. | PostgreSQL persistence and migration tests (#30). Production restore rehearsal remains open. |
| NFR-06 | Search paginates results without duplicate IDs within a stable Explore session. | Catalog API pagination checks (#35). |

Open quality targets include response-time thresholds, supported mobile browser versions, and backup recovery time and recovery-point targets.

## Related work

- [Current data model](data-model.md) — product types, shared options, component selections and photo context.
- GitHub Issue #6 — Functional Requirements
- GitHub Issue #9 — Initial Data Model
