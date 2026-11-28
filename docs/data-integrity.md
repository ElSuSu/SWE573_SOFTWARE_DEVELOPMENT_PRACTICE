# IndigenousCraft — Data Integrity and Deletion Decisions

> SWE573 · Decision record 28 November 2026 · Based on the instructor's classroom feedback
> Distinguish **implemented on draft PR #45**, **documented behavior**, and **future decisions**.

## Why this matters

A cultural craft record is not an isolated page. It has an owner, ordered images, materials, techniques, production processes, reusable attributes, a cultural origin, and possibly bookmarks and moderation reports. A naive hard delete may destroy related information or make saved references invalid. The project's first aim is a **stable, explainable model**, not the largest feature set.

## 1. Product soft deletion — implemented in PR #45

**Action:** owner clicks Delete and confirms.

Database effect: `products.is_deleted = 1`; the product row and its image/attribute/choice associations remain stored.

Visibility:
- Public Explore/search/detail and Related Crafts exclude deleted products.
- Public user profiles exclude deleted products.
- User's active My Products excludes deleted products.
- Bookmark references persist in storage but no longer display the deleted product.

Why: other users' historical relationships are preserved without exposing deleted content. Self-service restore has been deferred; no claim of a restore interface.

Tests: `test_draft_publish_edit_soft_delete` and `test_soft_delete_preserves_bookmark_record_but_hides_it`.

## 2. Product update — implemented in PR #45

**Action:** authenticated owner replaces the eight input groups and photo ordering.

Database effect: within the same SQLite connection and transaction, update the parent product and replace its owned `product_images`, `product_choices` and `product_attribute_selections` join rows. Commit occurs after all insertions, and errors trigger rollback.

Why: avoid partially saved images or conflicting selections after an edit. Product ownership is verified server-side.

Tests: `test_updating_product_replaces_children_and_preserves_authorization`. More failure-injection/transaction tests may be added later.

## 3. Shared new attribute option — implemented in PR #45

**Action:** user selects Other/Add New under a Product Type and attribute (e.g. Kilim -> Pattern -> Diamond Motif).

Database effect: reusable `attribute_options` entry is associated to a specific `attribute_definitions` row, itself owned by one `product_types` row. Unique key on attribute definition plus case-insensitive value limits duplicates.

Why: avoid adding a new database column for every different product characteristic; a new Kilim-specific option must never leak to Bowl.

Tests: `test_type_scoped_shared_attribute`, `test_type_specific_process_can_be_used_after_add_new`, and cross-type negative cases.

## 4. Report-based moderation — newly added in PR #45

Users can report published Products and active choices/attribute options. Reports store reporter ID, subject kind/id, reason, state and resolution actor/time.

- **Admin dismisses:** report state is updated, subject stays visible.
- **Admin hides Product:** product is soft-deleted.
- **Admin hides Option:** option gets `is_active=0`; references are **not cascaded or hard-deleted**. New selection lists and public attribute output hide the option. An attempt to re-create the hidden value is rejected, rather than bypassing moderation.
- **Authorization:** admin role is stored in DB; registration never grants this role. Explicit out-of-band promotion is required. An ordinary user cannot access the admin queue or resolve reports.

Known limitations: no role hierarchy beyond admin, no appeal/restore workflow, no moderation notification emails or reporting rate limit; concurrent resolution/administration needs further hardening. If all options on a previously published product are removed, that product may display an incomplete characteristic and must be repaired by the owner or admin. Do not claim perfect real-world governance.

Tests: `backend/tests/test_moderation.py`.

## 5. Account deletion — **not implemented, needs policy decision**

Instructor case study: if a creator leaves, deleting every craft can undermine other people's references and cultural documentation. A safer conceptual option is **account deactivation/anonymization** with published crafts retained as "Deleted Contributor" where rights/consent allow; drafts and personal data require a distinct privacy/retention policy. This is **not** implemented and must not be presented as a working feature.

Future design questions:
- Should an author be able to transfer, unpublish or archive contributions before leaving?
- How are personally identifying fields erased while cultural records remain?
- Are soft-deleted records physically purged after a retention period?
- How should GDPR/KVKK obligations, consent and media attribution affect retention?
- What happens to bookmarks and reports when an account is anonymized?

Do not implement blind cascade account deletion until these rules are agreed.

## 6. Why SQLite and relational associations?

Our Product Type / Attribute Definition / Option / Selection model expresses many-to-many and one-to-many relations explicitly. SQLite is appropriate for a reproducible classroom MVP, but deployment concurrency, migrations, backup/restore and security must be reviewed before public use. A future PostgreSQL migration could preserve the conceptual model without abandoning the relational approach.

## 7. Definition of Done for referential integrity

- [x] Backend code implements product soft deletion and public visibility filtering (draft branch).
- [x] Backend code implements option deactivation with reference preservation (draft branch).
- [x] Unit/integration tests exist for selected integrity scenarios (check latest GitHub CI result).
- [ ] Browser tests prove cross-user editing restrictions and report flow.
- [ ] Confirm migrations and rollback behavior with a persisted earlier-schema database.
- [ ] Define account-deletion and retention policy.
- [ ] Review moderation abuse controls and concurrency.
- [ ] Obtain instructor approval for release/deployment architecture.

Related: [Requirements](requirements.md), [Data Model](data-model.md), [Demo Script](demo-script.md), [Issue #46](../issues/46).
