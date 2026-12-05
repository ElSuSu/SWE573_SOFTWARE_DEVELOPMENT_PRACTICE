# IndigenousCraft — Cultural Crafts Portal

**SWE573 · Software Development Practice · Boğaziçi University**

IndigenousCraft is a product-centered information management system that links craft objects to materials, techniques, production processes, stories and cultural-origin locations.

> **Live demo:** [IndigenousCraft on Render](https://indigenouscraft-swe573.onrender.com/). The application is deployed from `main`.

**Course submission:** [Final deliverables](deliverables/README.md) · [Demo and verification guide](docs/submission-guide.md).

## Technology and architecture
- **Backend:** FastAPI on Render with Neon PostgreSQL. SQLite remains available for local development.
- **Frontend:** React + Vite/JavaScript (Node.js/npm are frontend development/build tools only)
- **Images:** Authenticated JPG, PNG, WebP and HEIC/HEIF uploads up to 25 MB per file, processed to a maximum of 5 MB. The deployed app stores uploaded files in PostgreSQL.
- **Location:** separate photographed location and cultural origin, with explicit Nominatim search and OpenStreetMap previews
- **Tests:** pytest and GitHub Actions; frontend build checked by CI

## Current functionality

- Public published-only Explore gallery, search, combined category, Product Type, origin, material, technique, color and year filters and sorting.
- Product Detail with images, zoom, thumbnails, attribute data, Cultural Story and related published crafts.
- Email/password registration, login and logout. Passwords are salted and hashed with scrypt, sessions are expiring bearer tokens.
- Password reset uses one-time links. Configure HTTPS delivery on Render or SMTP on a host that permits it.
- Create, save as draft, publish, edit and soft-delete crafts. A craft can contain optional named components with their own selections.
- Product-type-specific selectable values and Other/Add New, immediately reusable within that Product Type without admin pre-approval.
- Photo uploads, chosen cover, reordering and optional caption/source.
- Private Saved Crafts bookmarks and personal Draft/Published tabs.
- Public creator profiles with avatar upload, editable bio and published crafts.
- Community comments and stories on published crafts, with author controls and reporting.
- Reports and a protected admin queue. Admins can also soft-hide a published craft directly from its detail page. Admin accounts require explicit local promotion.

## Release checks

- [x] Verified the published chess set and its separately recorded parts on Render ([live detail](https://indigenouscraft-swe573.onrender.com/?product=18), [verification #47](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47)).
- [ ] Verify production password-reset email delivery, physical-phone uploads, live map lookup, photo permissions and instructor submission requirements ([release checklist](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/28)).

[Live demo](https://indigenouscraft-swe573.onrender.com/) · [PostgreSQL and Docker checks](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46167228501)

## How to run

See the [development guide](docs/development.md) for Windows setup and [Docker deployment](docs/postgresql-deployment.md) for a containerized installation.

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
- [Project management plan](docs/project-management.md)
- [Requirements](docs/requirements.md)
- [Data model](docs/data-model.md)
- [User stories](docs/user-stories.md)
- [Implemented API](docs/api-implemented.md)
- [QA strategy](docs/test-plan.md)
- [Traceability matrix](docs/traceability-matrix.md)
- [Data integrity and deletion decisions](docs/data-integrity.md)
- [10-minute customer demo script](docs/demo-script.md)
- [Milestone report](docs/milestone-demo-report.md)
- [Issues](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues)

**Instructor constraints:** Python backend is required. Instructor confirmation of the exact hosting and submission rules is tracked in [#17](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/17).

## PostgreSQL and deployment

See [PostgreSQL migration and deployment](docs/postgresql-deployment.md) for data import, persistent uploads, and Docker hosting.
