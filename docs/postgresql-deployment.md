# PostgreSQL migration and deployment

The live demo runs on Render with Neon PostgreSQL 16 in Frankfurt. The following steps describe how to reproduce the setup or import into a separate empty database.

Production runs FastAPI with the compiled React frontend on the same origin. Node is used in the Docker build stage. The running service needs PostgreSQL 16 and serves the frontend, API and uploaded images over one public HTTPS address when deployed through a managed host.

## Verify a migration locally

1. Stop craft edits and uploads. Keep the original SQLite file and upload directory together. The import reads SQLite via a consistent backup and never writes to the original.
2. Activate the Python environment and install `backend/requirements.txt`. Create a new, empty PostgreSQL database. Set `INDIGENOUSCRAFT_DATABASE_URL` in the current terminal using a local secret or the host secret manager.
3. Run from the repository root:

   ```powershell
   python -m backend.migrate_sqlite --sqlite backend/indigenouscraft.db --media-dir backend/uploads
   python -m uvicorn backend.main:app
   ```

   Substitute the actual SQLite and uploads paths if different. For an older SQLite database, missing columns and tables are added to the temporary snapshot. The import preserves IDs, records, hashed credentials and tokens, image URLs and uploaded bytes. It checks foreign keys and aborts if a referenced local upload is missing or the target already has data. A successful import prints per-table counts. Use a fresh target for another import.

4. Compare counts and test sign-in, representative products and drafts, bookmarks, search, photo download and a new upload. Restart FastAPI and check that the uploaded photo still loads. Use the existing Vite dev server for local frontend development.

## Build and run the production container

Use a Docker engine and a reachable PostgreSQL database. The build uses Node.js 22 and Python 3.12 in separate image stages. Set `INDIGENOUSCRAFT_DATABASE_URL` in the local shell or secret manager before running the container. Use a test database for a local trial.

```sh
docker build -t indigenouscraft:review .
docker run --rm -p 8000:8000 \
  --env INDIGENOUSCRAFT_DATABASE_URL \
  indigenouscraft:review
```

Open `http://localhost:8000/` and `http://localhost:8000/docs`. The image sets the frontend directory and defaults to port 8000. Render may override the port via `PORT`. Email transport is configured separately below.

## Public deployment

- Create a PostgreSQL 16 database with backups and a Docker web service on a host that runs Python containers (for example Render). Select `main`, the repository-root Dockerfile, and configure `INDIGENOUSCRAFT_DATABASE_URL` as a secret. For managed PostgreSQL, use the host's private connection string in the application and its approved TLS connection from the migration machine.
- Import the verified snapshot into production PostgreSQL before starting the web service. Keep the old app read-only during final cutover. SQLite files and local uploads are excluded from the Docker build.
- Set `INDIGENOUSCRAFT_FRONTEND_URL` to the public HTTPS URL for password reset links. Set the existing `INDIGENOUSCRAFT_SMTP_*` variables on a host that allows outbound SMTP. The [Render Free plan blocks ports 25, 465, and 587](https://render.com/articles/can-i-send-email-over-smtp-from-render). For HTTPS delivery, set `INDIGENOUSCRAFT_RESEND_API_KEY` in Render’s secret environment and `INDIGENOUSCRAFT_SMTP_FROM` to an address on the verified Resend domain. Redeploy and follow the email link to complete a reset. Confirm delivery to a controlled test inbox. Confirm public-use rights for bundled demo images and any migrated images before release.
- Verify the public root, `/api/v1/product-types`, a published craft and its photo in a signed-out session. Verify sign-in, draft visibility, a new upload and its persistence through a redeploy. Preserve the SQLite snapshot and uploads until the cutover is verified. To revert before accepting production writes, take the new service offline and resume the original app against SQLite.
