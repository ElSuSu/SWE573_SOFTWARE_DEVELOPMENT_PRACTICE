# IndigenousCraft — Running the Connected MVP (Feature Branch)

> SWE573 · Internal development guide · 28 November 2026
>
> Use the application branch `feature/postgresql-migration` for the live implementation locally. See [deployment](postgresql-deployment.md) for Render and Neon.

## Architecture

```text
React + Vite browser app (http://localhost:5173)
         | HTTP JSON + bearer token + image uploads
         v
Python FastAPI (http://127.0.0.1:8000)
         | sqlite3
         v
backend/indigenouscraft.db (local; gitignored)
         |
         +--> backend/uploads/ (local images; gitignored)
```

Node.js/npm are used **only** to run/build the frontend development toolchain; server-side API/business logic uses Python. Confirm the exact instructor's hosting requirements before deployment.

## 1. Switch safely to the feature branch

Run from your cloned repository root in VS Code:

```powershell
git status
git fetch origin
git switch feature/postgresql-migration
git pull origin feature/postgresql-migration
```

If `git status` shows uncommitted changes, save/commit/stash them first. Do not overwrite local files. The branch is not merged into `main` yet.

## 2. Start the Python backend

Windows PowerShell, from repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for FastAPI's interactive route documentation. The local SQLite file is created automatically. Without a PostgreSQL URL, this local mode needs no external database. Render uses PostgreSQL.

### Demo data (optional, local only)
With the backend stopped or in another shell using the active Python environment:

```powershell
$env:INDIGENOUSCRAFT_ALLOW_DEMO_SEED = "1"
python -m backend.seed_demo
# Adds four demo crafts: kilim, bowl, bag, necklace. No users are created.
```

This opt-in action inserts up to four locally visible example crafts and is idempotent for these record names. It uses existing frontend sample image files with **unverified photo licensing**. Use only for local demonstration; verify rights and attribution before any public release.

## 3. Start the React frontend

In a separate terminal, from repo root:

```powershell
cd frontend
npm ci
npm run dev
```

Open the URL printed by Vite, normally `http://localhost:5173`. For a custom backend URL, define `VITE_API_BASE_URL` in a local `frontend/.env.local` file (gitignored). Development CORS currently allows only localhost/127.0.0.1 port 5173.

## 4. Available connected workflows

- View published products with a stable randomized Explore feed, search structured values, combine type/location/material/technique filters, sort, and follow related crafts.
- Register and log in; bearer session is stored in browser session storage for the session.
- Create a craft with validated core fields and optional parts, photos first, 1–10 JPG/PNG/WebP files, cultural-origin search with explicit Nominatim request and OpenStreetMap preview.
- Save as private Draft or publish directly, edit own product and soft-delete after confirmation.
- Add missing Material/Technique/Process choices and type-specific attribute definitions/options immediately. New values are scoped to the selected Product Type and attribute.
- Private Saved Crafts bookmarks; after login, visitor's pending bookmark is completed.
- Report-based moderation and explicit admin review with non-destructive hide; admin status must be promoted out of band.
- Public creator profiles and private self-profile bio/avatar editing are connected to Python API.

### Known limitations
- **No production deployment.** Password reset by email has not been implemented.
- Public map preview uses OpenStreetMap embed and explicit Nominatim search, **not** a full click-to-select Leaflet picker.
- The new frontend has been built in GitHub CI, but full browser usability/keyboard/accessibility testing remains open.
- Image validation uses content-type, file length and header checks; full image decoding, moderation/scan, and deletion of orphan uploads are not yet implemented.
- Auth has salted scrypt hashes and expiring sessions, but rate-limiting, secure deployment configuration, account verification and threat modeling remain to do.
- The SQLite-to-PostgreSQL migration is tested. Future schema changes require an explicit migration and verification.

## 5. Reporting and administrator setup (development only)

Normal registration **never creates an administrator**. To grant admin privileges, first register a separate dedicated account. Stop the backend (or use a second terminal) and run **locally from the repo root**:

```powershell
$env:INDIGENOUSCRAFT_ALLOW_ADMIN_PROMOTION = "1"
python -m backend.promote_admin moderator_username --confirm
Remove-Item Env:\INDIGENOUSCRAFT_ALLOW_ADMIN_PROMOTION
```

Log out and log in with the promoted account to refresh its session. Only administrators see the Admin menu. Ordinary users can report a publicly published craft from its detail page; administrators can Dismiss or Hide a pending report in the Moderation Reports panel.

- Hide **Product** = soft delete; database record and existing references are not physically deleted.
- Hide **Attribute / Choice Option** = mark it inactive; historical associations remain in the database, but option is removed from public text/selection lists and cannot be selected for new crafts.
- Re-adding a previously hidden option is refused rather than bypassing moderation.
- There is no public administrator registration or privilege-changing API.
- In a public installation, admin access, abuse prevention, audit logging and operational controls need further review.

## 6. Run tests

From root in the Python environment:

```powershell
python -m pytest backend/tests -q
```

The test suite covers public/private visibility, account creation/login/logout, owner authorization, draft/publish/soft deletion, option isolation, advanced search, bookmarks, image uploads and profile privacy. **Record actual passing output after each change.** GitHub Actions runs FastAPI tests, a Vite build and a Chromium user journey. The PostgreSQL workflow tests migration and builds the Docker image.

## 7. Delivery quality gate

- [ ] GitHub CI passes on final PR head.
- [ ] Browser happy-path demo completed with real backend persistence.
- [ ] No accidental public access to drafts, soft-deleted products or private bookmarks.
- [ ] Instructor confirms deployment stack and submission method.
- [ ] Images and cultural narratives reviewed for attribution/accuracy.
- [ ] Nominatim/OpenStreetMap policies respected.
- [ ] Requirements, issue statuses and test evidence reconciled.
- [ ] Draft PR reviewed/merged only after approval and smoke test.
