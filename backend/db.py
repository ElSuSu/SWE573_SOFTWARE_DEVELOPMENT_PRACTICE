"""SQLite persistence foundation. Write routes will require authenticated ownership."""
import os
import sqlite3
from pathlib import Path
from typing import Iterator

DEFAULT_DB = Path(__file__).resolve().parent / "indigenouscraft.db"

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS product_types (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS products (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL,
 product_type_id INTEGER NOT NULL REFERENCES product_types(id),
 cultural_story TEXT NOT NULL, origin_name TEXT NOT NULL,
 latitude REAL, longitude REAL,
 status TEXT NOT NULL CHECK(status IN ('draft','published')),
 is_deleted INTEGER NOT NULL DEFAULT 0 CHECK(is_deleted IN (0,1)),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS product_images (
 id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
 image_url TEXT NOT NULL, sort_order INTEGER NOT NULL DEFAULT 0,
 is_cover INTEGER NOT NULL DEFAULT 0 CHECK(is_cover IN (0,1)),
 caption TEXT, source_name TEXT, source_url TEXT
);
CREATE TABLE IF NOT EXISTS attribute_definitions (
 id INTEGER PRIMARY KEY, product_type_id INTEGER NOT NULL REFERENCES product_types(id),
 name TEXT NOT NULL, UNIQUE(product_type_id,name)
);
CREATE TABLE IF NOT EXISTS attribute_options (
 id INTEGER PRIMARY KEY, attribute_definition_id INTEGER NOT NULL REFERENCES attribute_definitions(id),
 value TEXT NOT NULL COLLATE NOCASE, UNIQUE(attribute_definition_id,value)
);
CREATE TABLE IF NOT EXISTS product_attribute_selections (
 product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
 option_id INTEGER NOT NULL REFERENCES attribute_options(id),
 PRIMARY KEY(product_id,option_id)
);
CREATE INDEX IF NOT EXISTS idx_products_public ON products(status,is_deleted,created_at);
"""

def open_db(path: str | Path | None = None) -> sqlite3.Connection:
    db_file = Path(path or os.environ.get("INDIGENOUSCRAFT_DB_PATH", str(DEFAULT_DB)))
    db_file.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(db_file, check_same_thread=False)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.executemany("INSERT OR IGNORE INTO product_types(id,name) VALUES(?,?)",
                   ((1,"Kilim"),(2,"Bowl"),(3,"Bag"),(4,"Necklace")))
    db.commit()
    return db

def get_db() -> Iterator[sqlite3.Connection]:
    db = open_db()
    try:
        yield db
    finally:
        db.close()
