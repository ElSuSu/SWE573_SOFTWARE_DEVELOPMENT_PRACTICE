# IndigenousCraft milestone demo report

[Live demo](https://indigenouscraft-swe573.onrender.com/) · [PostgreSQL and Docker checks](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/actions/runs/46167228501)

The project uses FastAPI, React and PostgreSQL. The SQLite import preserved the existing account, session and catalog entries. Uploads now use PostgreSQL on Render. The form loads type-specific choices and supports multiple named components in one craft record.

## Evidence and remaining work

| Area | Evidence or remaining check |
|---|---|
| Deployment | Public homepage and type-option endpoints were checked on Render. |
| Data migration and build | GitHub Actions exercised SQLite import into PostgreSQL, retained uploads and built the Docker image. |
| Component details and photo location | API tests cover independent selections, editing, search and unverified origin. |
| Live craft walkthrough | Follow [#47](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47) for draft reopen and signed-out detail. |
| Delivery | Confirm course constraints, photo rights and final release checks in [#17](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/17), [#40](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/40) and [#28](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/28). |

[Demo script](demo-script.md) · [Test plan](test-plan.md)
