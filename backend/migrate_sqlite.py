"""Copy a read-only SQLite snapshot and local uploads into a fresh PostgreSQL database."""
import argparse
import os
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from .db import DATABASE_URL_ENV, connect_postgres, create_postgres_schema, open_sqlite
from .media import MAX_SIZE, UPLOAD_FILENAME

# Parent tables precede their dependents. Identity columns keep their original IDs.
TABLES = (
    'users', 'user_follows', 'sessions', 'password_reset_tokens', 'product_types', 'custom_product_types', 'products',
    'bookmarks', 'product_images', 'attribute_definitions', 'attribute_options',
    'product_attribute_selections', 'choice_options', 'product_choices', 'craft_contributions', 'moderation_reports',
    'product_context', 'product_descriptions', 'product_parts', 'product_part_choices', 'product_part_attributes',
)


def migrate(source_path: Path, media_path: Path, target_url: str) -> dict[str, int]:
    with TemporaryDirectory() as temp_dir:
        snapshot_path = Path(temp_dir) / 'snapshot.sqlite'
        source = sqlite3.connect(source_path.resolve().as_uri() + '?mode=ro', uri=True)
        snapshot = sqlite3.connect(snapshot_path)
        try:
            source.backup(snapshot)
        finally:
            snapshot.close()
            source.close()
        snapshot = open_sqlite(snapshot_path, seed=False)
        target = None
        try:
            if snapshot.execute('PRAGMA foreign_key_check').fetchone() is not None:
                raise ValueError('The SQLite snapshot contains broken foreign keys')
            target = connect_postgres(target_url)
            create_postgres_schema(target)
            for table in (*TABLES, 'uploaded_images'):
                if target.execute(f'SELECT 1 FROM {table} LIMIT 1').fetchone():
                    raise ValueError('The target must be empty. Use a fresh PostgreSQL database.')
            counts = {}
            for table in TABLES:
                rows = snapshot.execute(f'SELECT * FROM {table}')
                columns = [column[0] for column in rows.description]
                names = ', '.join('"' + name.replace('"', '""') + '"' for name in columns)
                values = ', '.join('?' for _ in columns)
                target.executemany(f'INSERT INTO {table} ({names}) VALUES ({values})', (tuple(row) for row in rows))
                count = target.execute(f'SELECT count(*) AS total FROM {table}').fetchone()['total']
                if count != snapshot.execute(f'SELECT count(*) FROM {table}').fetchone()[0]:
                    raise ValueError(f'Row count mismatch in {table}')
                counts[table] = count
                if 'id' in columns and count:
                    target.execute(f"""
                        SELECT setval(pg_get_serial_sequence('{table}', 'id'), GREATEST(MAX(id), 1))
                        FROM {table}
                    """)
            counts['uploaded_images'] = copy_uploads(snapshot, target, media_path)
            target.commit()
            return counts
        finally:
            snapshot.close()
            if target is not None:
                target.close()


def copy_uploads(snapshot, target, media_path: Path) -> int:
    references = snapshot.execute("""
        SELECT image_url AS url FROM product_images WHERE image_url LIKE '/media/%'
        UNION SELECT avatar_url FROM users WHERE avatar_url LIKE '/media/%'
    """)
    expected = {row['url'].removeprefix('/media/') for row in references}
    files = {file.name: file for file in media_path.glob('*')
             if file.is_file() and UPLOAD_FILENAME.fullmatch(file.name)}
    if missing := expected - files.keys():
        raise ValueError(f'{len(missing)} referenced uploads are missing from the source directory')
    for filename, file in files.items():
        with file.open('rb') as stream:
            data = stream.read(MAX_SIZE + 1)
        if not 0 < len(data) <= MAX_SIZE:
            raise ValueError('A source upload is empty or exceeds 5 MB')
        target.execute('INSERT INTO uploaded_images(filename,data) VALUES(?,?)', (filename, data))
    return len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sqlite', type=Path, required=True)
    parser.add_argument('--media-dir', type=Path, required=True)
    args = parser.parse_args()
    target_url = os.environ.get(DATABASE_URL_ENV)
    if not target_url:
        parser.error(f'Set {DATABASE_URL_ENV} before importing')
    for table, count in migrate(args.sqlite, args.media_dir, target_url).items():
        print(f'{table}: {count}')


if __name__ == '__main__':
    main()

