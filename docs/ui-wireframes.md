# Initial UI wireframes and implementation review

The [UI Mockups wiki](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/wiki/UI-Mockups) records the original screens and visitor journey. The wireframes below show how the primary content and actions are arranged. The story references point to [the project’s user stories](user-stories.md).

| Screen | Low-fidelity layout, top to bottom | Stories |
| --- | --- | --- |
| Home | Brand and account actions → search and category navigation → featured crafts and gallery cards | US-01, US-03 |
| Search | Search field and Advanced Search → category and type controls → result cards and progressive loading | US-03 |
| Craft detail | Photo gallery with enlargement → title and cultural story → structured details and related crafts → save and share actions | US-02, US-09, US-11, US-12 |
| Add or edit | Photos and identity → origin and photographed location → whole or part description → draft and publish actions | US-05, US-06, US-07, US-08, US-11, US-12 |
| Profile | Public username, avatar and bio → published crafts. The owner can edit profile data and use My Products and Saved Crafts. | US-09, US-10 |
| Account access | Sign-in dialog → email and password → sign in, create an account, or request a reset | US-04 |

## Journey

1. Explore or search, open a published craft, then open the contributor profile or copy the public link.
2. Sign in to save a published craft or create a new one. Save a private draft and reopen it from My Products.
3. Complete the required publication fields, publish, and open the detail as a visitor.

## Changes observed during implementation

- Home and Search share Explore. Search and filters update the gallery in the same view.
- On the craft detail, the gallery and story appear ahead of the overview, parts and locations. The long story can be expanded. Save and Copy Link are near the title.
- The editor supports named parts with their own attributes and keeps photographed location separate from cultural origin. A contributor editing a published craft can save a private draft copy.
- Public profiles show published crafts. My Products and Saved Crafts provide the owner’s private lists. Community comments and stories appear on craft detail.
- Sign-in and registration share an account dialog. Password reset logic is locally tested and live email delivery is tracked in [#31](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/31).

[Published craft detail](https://indigenouscraft-swe573.onrender.com/?product=18) · [Verification evidence](verification-evidence.md) · [Screenshot package tracking](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/41)
