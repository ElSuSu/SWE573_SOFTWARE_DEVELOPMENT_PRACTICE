"""FastAPI entrypoint for IndigenousCraft."""
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from .db import DATABASE_URL_ENV, initialize_postgres
from fastapi.middleware.cors import CORSMiddleware
from .catalog import router as catalog_router
from .auth import router as auth_router
from .products import router as products_router
from .options import router as options_router
from .bookmarks import router as bookmarks_router
from .media import router as media_router
from .profile import router as profile_router
from .moderation import router as moderation_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    url = os.environ.get(DATABASE_URL_ENV)
    if url:
        await run_in_threadpool(initialize_postgres, url)
    elif os.environ.get("INDIGENOUSCRAFT_FRONTEND_DIR"):
        raise RuntimeError(f"{DATABASE_URL_ENV} is required for deployment")
    yield


app = FastAPI(title="IndigenousCraft API", lifespan=lifespan)
frontend_dir = os.environ.get("INDIGENOUSCRAFT_FRONTEND_DIR")
# Development-only browser origins; deployment needs an explicit approved origin.
app.add_middleware(CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"])
app.include_router(catalog_router)
app.include_router(auth_router)
app.include_router(products_router)
app.include_router(options_router)
app.include_router(bookmarks_router)
app.include_router(media_router)
app.include_router(profile_router)
app.include_router(moderation_router)

if not frontend_dir:
    @app.get("/")
    def home():
        return {"message": "Welcome to IndigenousCraft API!"}

@app.get("/crafts")
def get_crafts():
    """Legacy demo endpoint; use /api/v1/products for persistent records."""
    return [
        {"id": 1, "name": "Iznik Ceramics", "country": "Türkiye"},
        {"id": 2, "name": "Suzani Embroidery", "country": "Uzbekistan"},
        {"id": 3, "name": "Batik", "country": "Indonesia"}
    ]

if frontend_dir:
    app.mount("/", StaticFiles(directory=Path(frontend_dir), html=True), name="frontend")
