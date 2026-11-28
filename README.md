# IndigenousCraft — Cultural Crafts Portal

**SWE573 · Software Development Practice · Boğaziçi University**

IndigenousCraft is a product-centered information management system that links craft objects to materials, techniques, production processes, stories and cultural-origin locations.

> **Live demo:** [IndigenousCraft on Render](https://indigenouscraft-swe573.onrender.com/). The current deployment comes from `feature/postgresql-migration`.

## Technology and architecture
- **Backend:** FastAPI on Render with Neon PostgreSQL. SQLite remains available for local development.
- **Frontend:** React + Vite/JavaScript (Node.js/npm are frontend development/build tools only)
- **Images:** Authenticated JPG, PNG and WebP uploads up to 5 MB. The deployed app stores uploaded files in PostgreSQL.
- **Location:** explicit Nominatim place search and OpenStreetMap preview (Leaflet picker not yet implemented)
- **Tests:** pytest and GitHub Actions; frontend build checked by CI

## Current functionality

- Public published-only Explore gallery, search, combined Product Type/location/material/technique filters and sorting.
- Product Detail with images, zoom, thumbnails, attribute data, Cultural Story and related published crafts.
- Email/password registration, login and logout. Passwords are salted and hashed with scrypt, sessions are expiring bearer tokens.
- Password reset token flow and SMTP delivery integration (email sending requires server SMTP environment configuration).
- Create, save as draft, publish, edit and soft-delete crafts. A craft can contain optional named components with their own selections.
- Product-type-specific selectable values and Other/Add New, immediately reusable within that Product Type without admin pre-approval.
- Photo uploads, chosen cover, reordering and optional caption/source.
- Private Saved Crafts bookmarks and personal Draft/Published tabs.
- Public profile API and editable profile API; public creator profile and self-profile editor screens are connected.
- Report-based moderation: user reports, protected admin queue, soft hiding of products/options without erasing historical references. Admin accounts require explicit local promotion.

## Release checks

- [ ] Reopen the chess-set draft and check the board and pieces on the signed-out detail page after publication ([#47](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47)).
- [ ] Verify SMTP delivery, photo provenance, accessibility and instructor submission requirements.

[Live demo](https://indigenouscraft-swe573.onrender.com/) · [PostgreSQL and Docker checks](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46167228501)

## How to run

The source on `main` is the earlier scaffold. To run the deployed implementation locally, first switch to `feature/postgresql-migration`.

See [Step-by-step development guide](docs/development.md) for Windows/VS Code instructions, isolated demo seed, exact commands and test checklists.

Quick start (repository root; Python environment activated):

```powershell
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --reload
```

In a second terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Frontend: `http://localhost:5173`. FastAPI documentation: `http://127.0.0.1:8000/docs`.

Automated backend test command from repository root:

```powershell
python -m pytest backend/tests -q
```

## Project management and specifications

- [Use cases and diagrams](docs/craft-design.md)
- [Requirements traceability](docs/traceability-matrix.md)

- [Project management plan](docs/project-management.md)
- [Requirements](docs/requirements.md)
- [Data model](docs/data-model.md)
- [User stories](docs/user-stories.md)
- [API contract](docs/api-contract.md)
- [QA strategy](docs/test-plan.md)
- [Traceability matrix](docs/traceability-matrix.md)
- [Data integrity and deletion decisions](docs/data-integrity.md)
- [10-minute customer demo script](docs/demo-script.md)
- [Milestone report draft](docs/milestone-demo-report.md)
- [Issues](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues)

**Instructor constraints:** Python backend is required. Confirm exact hosting/Node development restrictions and release deadline in issue #17 before deployment.

## PostgreSQL and deployment

See [PostgreSQL migration and deployment](docs/postgresql-deployment.md) for data import, persistent uploads, and Docker hosting.
