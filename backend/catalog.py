"""Public read-only catalogue: draft/deleted records never exposed."""
import sqlite3
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query
from .db import get_db

router = APIRouter(prefix="/api/v1", tags=["Catalogue"])

def serialize_product(row: sqlite3.Row, db: sqlite3.Connection) -> dict:
    images = db.execute(
        """SELECT image_url,caption,source_name,source_url,is_cover
           FROM product_images WHERE product_id=? ORDER BY sort_order,id""",
        (row["id"],)
    ).fetchall()
    return {
        "id":row["id"], "name":row["name"],
        "product_type":row["product_type"],
        "cultural_story":row["cultural_story"],
        "location":{"place_name":row["origin_name"],
                    "latitude":row["latitude"],"longitude":row["longitude"]},
        "images":[dict(image) for image in images],
        "created_at":row["created_at"],
    }

@router.get("/product-types")
def list_product_types(db: Annotated[sqlite3.Connection, Depends(get_db)]):
    return [dict(row) for row in db.execute(
        "SELECT id,name FROM product_types ORDER BY id").fetchall()]

@router.get("/products")
def list_products(
    db: Annotated[sqlite3.Connection, Depends(get_db)],
    q: str | None = Query(default=None, max_length=100),
    product_type: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    filters = ["p.status = 'published'", "p.is_deleted=0"]
    params: list[str | int] = []
    if q:
        filters.append("(LOWER(p.name) LIKE ? OR LOWER(p.cultural_story) LIKE ? OR LOWER(p.origin_name) LIKE ?)")
        params.extend([f"%{q.lower()}%"]*3)
    if product_type:
        filters.append("pt.name=?")
        params.append(product_type)
    sql = f"""SELECT p.*,pt.name AS product_type FROM products p
       JOIN product_types pt ON pt.id=p.product_type_id
       WHERE {' AND '.join(filters)} ORDER BY p.created_at DESC,p.id DESC
       LIMIT ? OFFSET ?"""
    rows = db.execute(sql,[*params,limit,offset]).fetchall()
    return [serialize_product(row,db) for row in rows]

@router.get("/products/{product_id}")
def get_product(product_id: int, db: Annotated[sqlite3.Connection, Depends(get_db)]):
    row = db.execute(
        """SELECT p.*,pt.name AS product_type FROM products p
           JOIN product_types pt ON pt.id=p.product_type_id
           WHERE p.id=? AND p.status='published' AND p.is_deleted=0""",
        (product_id,)
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404,detail="Product not found")
    return serialize_product(row,db)
