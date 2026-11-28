# IndigenousCraft — Cultural Crafts Portal

> **Live demo:** [IndigenousCraft on Render](https://indigenouscraft-swe573.onrender.com/). The deployed version and its documentation are kept on `feature/postgresql-migration`.
>
> [Current requirements](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/blob/feature/postgresql-migration/docs/requirements.md) · [Use cases, data flow and state chart](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/blob/feature/postgresql-migration/docs/craft-design.md) · [PostgreSQL ERD](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/blob/feature/postgresql-migration/docs/data-model.md#current-postgresql-model-for-components) · [Traceability and tests](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/blob/feature/postgresql-migration/docs/traceability-matrix.md)

**SWE573 · Software Development Practice · Boğaziçi University**

IndigenousCraft is a product-centered cultural crafts information management system for exploring and documenting craft objects, their materials, techniques, production processes, cultural stories and geographic origins.

> **Development status (28 November 2026): early UI prototype plus FastAPI starter.** This is not yet a deployed or production-ready application. The frontend currently displays hardcoded sample crafts; backend persistence, login and most features are pending.

## Technology

| Layer | Current / planned technology | Status |
| --- | --- | --- |
| Frontend | React + Vite (JavaScript) | Initial prototype committed |
| Backend | Python + FastAPI | Starter routes committed |
| Database | SQLite (proposed) | Not integrated |
| Maps | Leaflet + OpenStreetMap + Nominatim (proposed) | Not integrated |

**Instructor rule:** Python backend is required. Exact restrictions relating to JavaScript/Node.js and hosting must be confirmed in [issue #17](../../issues/17). Node.js currently supports the Vite development toolchain; it is not the application backend. No deployment is claimed.

## Features currently visible in the prototype
- Sample masonry-style Explore/Home gallery
- Search and simple filters over hardcoded sample records
- Sample Product Detail view with materials, techniques, production process and Cultural Story
- Thumbnail gallery, previous/next controls and lightbox zoom

**Not yet implemented end-to-end:** account registration/login, product creation/drafts/publishing, API-backed CRUD/database, geolocation, bookmark, dynamic search and user profiles. See [implementation backlog](../../issues).

## Local development

Prerequisites: Python 3, Node.js/npm (for frontend development), Git.

### Backend
From the repository root, create and activate a Python virtual environment (Windows PowerShell example):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install fastapi uvicorn
uvicorn backend.main:app --reload
```

Available starter routes: `http://127.0.0.1:8000/`, `http://127.0.0.1:8000/crafts`, and interactive FastAPI docs at `http://127.0.0.1:8000/docs`. The `/crafts` route returns **sample data**, not persistent records. Dependency pinning/requirements file verification remains a release task.

### Frontend
In a separate terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL shown by Vite (typically `http://localhost:5173`). This is a **local development server, not internet deployment**.

## MVP requirements

Every craft record contains eight required inputs: **Product Name, Product Type, Materials, Techniques, Production Process, Location, Images, Cultural Story**. Initial product types are Kilim, Bowl, Bag and Necklace.

Product-type-specific selections support **Other / Add New**. Following the approved 17 November 2026 change, new options become available immediately inside the **same Product Type and attribute**, without admin pre-approval. Report-based moderation is the intended future mechanism.

## Project documentation

- [Project management plan](docs/project-management.md) — phases, priorities, risks, issue tracking
- [Functional requirements](docs/requirements.md) — FR-01 to FR-25
- [Conceptual data model and ERD](docs/data-model.md)
- [User stories and acceptance criteria](docs/user-stories.md)
- [Proposed FastAPI endpoint contract](docs/api-contract.md) — **proposed**, not implemented
- [QA and test plan](docs/test-plan.md) — **planned**, not executed

## GitHub tracking
- [All issues](../../issues)
- [Milestones](../../milestones)
- [Project boards](../../projects)

Issue completion means its **specific scoped deliverable** was verified; closed prototype issues do not imply the full product is ready.

## Before final delivery

- Complete Python backend, database and authentication.
- Connect React components to persistent backend APIs.
- Implement key product workflows, search, geography and profiles.
- Run unit/integration/manual tests and record results.
- Confirm instructor-approved submission/deployment procedure.
- Validate image licensing and cultural source attribution.

**License:** not specified. Do not assume demonstration images are freely reusable.
