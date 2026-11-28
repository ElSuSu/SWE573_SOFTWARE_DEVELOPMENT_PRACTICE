"""SQLite persistence foundation. Write routes will require authenticated ownership."""
import os
import sqlite3
from pathlib import Path
from typing import Iterator

import psycopg
from psycopg.rows import dict_row

DEFAULT_DB = Path(__file__).resolve().parent / "indigenouscraft.db"

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE COLLATE NOCASE,
 email TEXT NOT NULL UNIQUE COLLATE NOCASE, password_hash TEXT NOT NULL,
 bio TEXT, avatar_url TEXT,
 is_admin INTEGER NOT NULL DEFAULT 0 CHECK(is_admin IN (0,1)),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS sessions (
 token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 expires_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS password_reset_tokens (
 token_hash TEXT PRIMARY KEY,
 user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 expires_at TEXT NOT NULL,
 used INTEGER NOT NULL DEFAULT 0 CHECK(used IN (0,1))
);
CREATE INDEX IF NOT EXISTS idx_reset_user ON password_reset_tokens(user_id);
CREATE TABLE IF NOT EXISTS product_types (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS products (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL,
 owner_id INTEGER REFERENCES users(id),
 product_type_id INTEGER NOT NULL REFERENCES product_types(id),
 cultural_story TEXT NOT NULL, origin_name TEXT NOT NULL,
 latitude REAL, longitude REAL,
 status TEXT NOT NULL CHECK(status IN ('draft','published')),
 is_deleted INTEGER NOT NULL DEFAULT 0 CHECK(is_deleted IN (0,1)),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS bookmarks (
 user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(user_id,product_id)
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
CREATE UNIQUE INDEX IF NOT EXISTS ix_attribute_name ON attribute_definitions(product_type_id,name COLLATE NOCASE);
CREATE TABLE IF NOT EXISTS attribute_options (
 id INTEGER PRIMARY KEY, attribute_definition_id INTEGER NOT NULL REFERENCES attribute_definitions(id),
 value TEXT NOT NULL COLLATE NOCASE,
 is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1)),
 UNIQUE(attribute_definition_id,value)
);
CREATE TABLE IF NOT EXISTS product_attribute_selections (
 product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
 option_id INTEGER NOT NULL REFERENCES attribute_options(id),
 PRIMARY KEY(product_id,option_id)
);
CREATE TABLE IF NOT EXISTS choice_options (
 id INTEGER PRIMARY KEY, product_type_id INTEGER REFERENCES product_types(id),
 kind TEXT NOT NULL CHECK(kind IN ('material','technique','process')),
 label TEXT NOT NULL COLLATE NOCASE,
 is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1)),
 UNIQUE(product_type_id,kind,label)
);
CREATE TABLE IF NOT EXISTS product_choices (
 product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
 option_id INTEGER NOT NULL REFERENCES choice_options(id),
 PRIMARY KEY(product_id,option_id)
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_global_choice ON choice_options(kind,label) WHERE product_type_id IS NULL;
CREATE TABLE IF NOT EXISTS moderation_reports (
 id INTEGER PRIMARY KEY,
 reporter_id INTEGER NOT NULL REFERENCES users(id),
 subject_type TEXT NOT NULL CHECK(subject_type IN ('product','attribute_option','choice_option')),
 subject_id INTEGER NOT NULL,
 reason TEXT NOT NULL CHECK(length(trim(reason)) BETWEEN 5 AND 1000),
 status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','dismissed','actioned')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 resolved_by INTEGER REFERENCES users(id),
 resolved_at TEXT,
 UNIQUE(reporter_id,subject_type,subject_id)
);
CREATE INDEX IF NOT EXISTS idx_reports_pending ON moderation_reports(status,created_at);
CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_products_owner ON products(owner_id);
CREATE INDEX IF NOT EXISTS idx_products_public ON products(status,is_deleted,created_at);
"""

class PostgresConnection:
    """Execute the application's parameterized SQL using psycopg."""

    def __init__(self, connection):
        self.connection = connection

    def execute(self, query, params=None):
        if params is None:
            return self.connection.execute(query)
        return self.connection.execute(query.replace("?", "%s"), params)

    def executemany(self, query, rows):
        with self.connection.cursor() as cursor:
            cursor.executemany(query.replace("?", "%s"), rows)

    def commit(self):
        self.connection.commit()

    def rollback(self):
        self.connection.rollback()

    def close(self):
        self.connection.close()


Database = sqlite3.Connection | PostgresConnection
Row = sqlite3.Row | dict
INTEGRITY_ERRORS = (sqlite3.IntegrityError, psycopg.IntegrityError)
DATABASE_URL_ENV = "INDIGENOUSCRAFT_DATABASE_URL"


def connect_postgres(url: str) -> PostgresConnection:
    return PostgresConnection(psycopg.connect(url, row_factory=dict_row, connect_timeout=5))


def create_postgres_schema(db: PostgresConnection):
    # Serialize initialization and imports against the same target database.
    db.execute("SELECT pg_advisory_xact_lock(731573)")
    schema = Path(__file__).with_name("postgres_schema.sql").read_text(encoding="utf-8")
    db.execute(schema)


def initialize_postgres(url: str):
    db = connect_postgres(url)
    try:
        create_postgres_schema(db)
        seed_defaults(db)
        for table in ("product_types", "choice_options"):
            db.execute(f"""
                SELECT setval(pg_get_serial_sequence('{table}', 'id'),
                    GREATEST(COALESCE(MAX(id), 1),
                        nextval(pg_get_serial_sequence('{table}', 'id'))))
                FROM {table}
            """)
        db.commit()
    finally:
        db.close()


def open_db(path: str | Path | None = None) -> Database:
    if path is None and (url := os.environ.get(DATABASE_URL_ENV)):
        return connect_postgres(url)
    return open_sqlite(path)


def open_sqlite(path: str | Path | None = None, *, seed: bool = True) -> sqlite3.Connection:
    db_file = Path(path or os.environ.get("INDIGENOUSCRAFT_DB_PATH", str(DEFAULT_DB)))
    db_file.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(db_file, check_same_thread=False)
    db.row_factory = sqlite3.Row
    # Legacy pre-PR SQLite databases had no owner column; upgrade safely.
    columns = {row['name'] for row in db.execute('PRAGMA table_info(products)')}
    if columns and 'owner_id' not in columns:
        db.execute('ALTER TABLE products ADD COLUMN owner_id INTEGER REFERENCES users(id)')
    user_cols = {row['name'] for row in db.execute('PRAGMA table_info(users)')}
    for col in ('bio','avatar_url'):
        if user_cols and col not in user_cols:
            db.execute('ALTER TABLE users ADD COLUMN ' + col + ' TEXT')
    if user_cols and 'is_admin' not in user_cols:
        db.execute('ALTER TABLE users ADD COLUMN is_admin INTEGER NOT NULL DEFAULT 0 CHECK(is_admin IN (0,1))')
    for table in ('attribute_options','choice_options'):
        option_cols={row['name'] for row in db.execute('PRAGMA table_info(' + table + ')')}
        if option_cols and 'is_active' not in option_cols:
            db.execute('ALTER TABLE ' + table + ' ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1))')
    db.executescript(SCHEMA)
    if seed:
        seed_defaults(db)
    db.commit()
    return db


def seed_defaults(db: Database):
    db.executemany("INSERT INTO product_types(id,name) VALUES(?,?) ON CONFLICT DO NOTHING",
                   ((1,"Kilim"),(2,"Bowl"),(3,"Bag"),(4,"Necklace")))
    db.executemany("INSERT INTO choice_options(product_type_id,kind,label) VALUES(?,?,?) ON CONFLICT DO NOTHING",(
        (1,'material','Wool'),(1,'material','Cotton'),
        (1,'technique','Weaving'),(2,'material','Clay'),
        (2,'technique','Pottery'),(3,'material','Fabric'),
        (3,'technique','Sewing'),(4,'material','Beads'),
        (4,'technique','Beading'),
        (None,'process','Preparing Materials'),(None,'process','Assembly'),
        (None,'process','Finishing'),
    ))

def get_db() -> Iterator[Database]:
    db = open_db()
    try:
        yield db
    finally:
        db.close()

