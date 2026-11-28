# IndigenousCraft — User Stories and Acceptance Criteria

> SWE573 · 28 November 2026 · Planned features unless implementation is explicitly evidenced.
> Traceability: [Requirements](requirements.md) · [Implementation issues](../issues)

## Visitor stories

### US-01 Explore published crafts (FR-01, FR-18)
**As a** visitor, **I want** to browse published crafts, **so that** I can discover cultural heritage without creating an account.
- Given public and draft crafts exist, when I open Explore, then only published and non-deleted crafts are shown.
- Given I scroll for more, when the next batch loads, then no craft repeats within that browsing session.
**Issue:** #35. **Status:** Planned (sample-only Home prototype completed in #43).

### US-02 View details (FR-01, FR-22, FR-23)
**As a** visitor, **I want** craft photos, structured details, Cultural Story and related works, **so that** I can understand the craft.
- Given a published craft, when I open it, then title, location, materials, techniques, production process and story are displayed.
- When I select a thumbnail or image, then carousel/lightbox controls operate.
- Related crafts are published products of the same Product Type, at most six initially.
**Issue:** #37. **Status:** Partially prototyped (#44); backend integration pending.

### US-03 Find crafts (FR-19–FR-21)
**As a** visitor, **I want** text search and combined attribute filters, **so that** I can locate relevant crafts.
- Search considers product name and confirmed structured fields.
- Given multiple filters, every specified filter must match; empty criteria do not restrict.
- Sort supports Most Relevant, Newest First and Oldest First.
**Issue:** #35. **Status:** Mock-data filters only.

## Registered user stories

### US-04 Create account and log in (FR-02, FR-03)
**As a** visitor, **I want** email/password registration and login, **so that** I can create and save crafts.
- Unique email and username required; passwords stored securely, never plaintext.
- Invalid credentials do not authenticate; password reset tokens expire and are single-use.
**Issue:** #31. **Status:** Planned.

### US-05 Create and draft craft (FR-06–FR-14, FR-17)
**As a** creator, **I want** one photos-first form and Save as Draft, **so that** I can prepare a complete craft privately.
- Eight required fields must be present for either Save as Draft or Publish.
- Images: 1–10, selectable cover, reordering, optional caption/source.
- Draft is visible only to authorized owner and is not public.
- Leaving with unsaved changes prompts a warning.
**Issues:** #29, #32. **Status:** Planned.

### US-06 Publish, edit and delete my craft (FR-14–FR-16)
**As a** creator, **I want** to publish, update and soft-delete my craft, **so that** I can manage public information.
- Publication becomes public directly without admin approval.
- Only owner can edit/delete; delete requires confirmation and hides the craft without physical removal.
- Published → Draft transition is not available.
**Issue:** #32. **Status:** Planned.

### US-07 Extend product-specific options (FR-09–FR-10)
**As a** creator, **I want** Other / Add New for missing attribute values, **so that** the classification grows naturally.
- Added option becomes available immediately to other users in the **same Product Type and attribute**, with no pre-approval.
- Value does not leak into another Product Type or attribute.
- Report-based moderation replaces pre-approval; detailed moderation workflow is separately staged.
**Issue:** #33. **Status:** Planned; requirement revised 17 November 2026.

### US-08 Select a cultural origin (FR-11)
**As a** creator, **I want** to select one cultural-origin location on a map, **so that** the craft can be placed geographically.
- Persist one selected origin for each craft; not necessarily seller address.
- Geocoding search is explicitly submitted; respect attribution/provider policy.
**Issue:** #34. **Status:** Planned.

### US-09 Save and find bookmarked crafts (FR-24–FR-25)
**As a** user, **I want** private bookmarks and a Copy Link action, **so that** I can revisit or share published crafts.
- Guest clicking Save sees login prompt; private Saved Crafts cannot be viewed by others.
- Copy Link points only to public published crafts.
**Issue:** #36. **Status:** Planned.

### US-10 Manage profile and crafts (FR-04–FR-05)
**As a** creator, **I want** public profile and private My Products tabs, **so that** I can present published works and manage drafts.
- Public sees username and only published crafts; bio/avatar optional.
- Private Drafts and Published tabs show only products owned by current user.
**Issue:** #36. **Status:** Planned.

## Cross-cutting acceptance
- Authorization is checked in Python FastAPI, not only by React controls.
- Tests and demo evidence must be attached before moving implementation issues to Done.
- Comments and Compare Crafts are outside current MVP scope.

## US-11 Describe craft components (FR-26)

As a contributor, I want to describe a board and its pieces separately so readers can tell which materials and techniques belong to each.

- Draft and edit flows retain each component and its selections.
- Published detail shows the components separately.
- A craft can be saved without components. Invalid type-specific choices and duplicate component names are rejected.

## US-12 Record the photographed location (FR-11, FR-27)

As a contributor, I want to record where I took a photo even when the craft's origin is unverified. The published detail shows the photographed location separately. A search for the location can find the craft, while an Origin filter uses cultural origin.
