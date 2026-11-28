# IndigenousCraft architecture

[Live demo](https://indigenouscraft-swe573.onrender.com/) · [PostgreSQL and Docker checks](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46167228501)

| Layer | Current deployment | Local development |
|---|---|---|
| Browser | React calls the API on the same origin | Vite dev server |
| Application | Render runs FastAPI and serves the built React files | Uvicorn with the same routes |
| Persistence | Neon PostgreSQL stores catalog, accounts, sessions and image bytes | SQLite by default; PostgreSQL can be configured |

## Data and authorization

FastAPI verifies bearer sessions and checks ownership for craft updates and deletion. Admin-only moderation routes check the account role. Public queries filter out drafts and soft-deleted crafts. Image URLs are served separately; a known URL is publicly retrievable.

FastAPI validates catalog selections before writing. A craft edit replaces its selected choices, components, photo metadata and photographed location in a transaction. Relational foreign keys preserve valid links between crafts, options and parts.

Node builds the React frontend in Docker. Python runs the deployed application. Map searches run from the browser using Nominatim, and the origin preview uses OpenStreetMap.

[PostgreSQL ERD](data-model.md) · [Data flow](craft-design.md#data-flow) · [API contract](api-contract.md) · [Deployment and migration](postgresql-deployment.md)
