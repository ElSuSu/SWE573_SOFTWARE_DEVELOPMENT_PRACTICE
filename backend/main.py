"""FastAPI entrypoint for IndigenousCraft."""
from fastapi import FastAPI
from .catalog import router as catalog_router

app = FastAPI(title="IndigenousCraft API")
app.include_router(catalog_router)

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
