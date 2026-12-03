"""Public read-only catalogue. Draft/deleted records are never exposed."""
import json
from typing import Annotated, Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, field_validator
from .auth import current_user
from .db import get_db, Database, PostgresConnection, Row
from .type_fields import HOME_LIVING_GROUPS, PHYSICAL_OPTIONS, TYPE_NAV

router = APIRouter(prefix='/api/v1', tags=['Catalogue'])

TURKISH_CHARS = 'ÇĞİIÖŞÜçğıöşü'
SEARCH_CHARS = 'cgiiosucgiosu'
SEARCH_ALIASES = {
    'nar': 'Pomegranate ornament', 'nar obje': 'Pomegranate ornament',
    'bust': 'Bust', 'figur in': 'Figurine', 'figurin': 'Figurine',
    'filografi': 'String art plaque', 'ay yildiz': 'Crescent and star',
    'ruj': 'Wet-activated lip color', 'dudak boyasi': 'Wet-activated lip color',
    'turk kahvesi': 'Turkish coffee cup set', 'kahve fincani': 'Turkish coffee cup set',
    'fincan': 'Turkish coffee cup set', 'tig isi': 'Crochet',
}


def normalized(value: str) -> str:
    return value.translate(str.maketrans(TURKISH_CHARS, SEARCH_CHARS)).lower()


def normalize_tag(value: str) -> str:
    return ' '.join(value.split()).casefold().replace('i\u0307', 'i')


def search_sql(expression: str) -> str:
    for source, target in zip(TURKISH_CHARS, SEARCH_CHARS, strict=True):
        expression = f"REPLACE({expression}, '{source}', '{target}')"
    return f'LOWER({expression})'


def contains(value: str) -> str:
    return '%' + normalized(value).replace('!', '!!').replace('%', '!%').replace('_', '!_') + '%'


def serialize_parts(db: Database, product_id: int, include_ids: bool, descriptions: dict) -> list[dict]:
    parts = db.execute(
        'SELECT position,name FROM product_parts WHERE product_id=? ORDER BY position', (product_id,)
    ).fetchall()
    result = []
    for part in parts:
        key = (product_id, part['position'])
        choices = db.execute("""SELECT c.id,c.kind,c.label FROM product_part_choices pc
            JOIN choice_options c ON c.id=pc.option_id
            WHERE pc.product_id=? AND pc.position=? AND c.is_active=1 ORDER BY c.label""", key).fetchall()
        attributes = db.execute("""SELECT o.id,d.name AS attribute,o.value FROM product_part_attributes pa
            JOIN attribute_options o ON o.id=pa.option_id
            JOIN attribute_definitions d ON d.id=o.attribute_definition_id
            WHERE pa.product_id=? AND pa.position=? AND o.is_active=1 ORDER BY d.name,o.value""", key).fetchall()
        data = {'name': part['name'], 'description': descriptions.get(part['position']), 'attributes': [
            {'attribute': item['attribute'], 'value': item['value']} for item in attributes
        ]}
        for kind, labels, ids in (
            ('material', 'materials', 'material_ids'), ('technique', 'techniques', 'technique_ids'),
            ('process', 'production_process', 'production_process_ids'),
        ):
            data[labels] = [item['label'] for item in choices if item['kind'] == kind]
            if include_ids:
                data[ids] = [item['id'] for item in choices if item['kind'] == kind]
        if include_ids:
            data['attribute_option_ids'] = [item['id'] for item in attributes]
        result.append(data)
    return result


def serialize_product(row: Row, db: Database, *, include_part_ids: bool = False) -> dict:
    images = db.execute('''SELECT image_url,caption,source_name,source_url,is_cover
                           FROM product_images WHERE product_id=? ORDER BY sort_order,id''',
                        (row['id'],)).fetchall()
    choices = db.execute('''SELECT c.kind,c.label FROM product_choices pc
                            JOIN choice_options c ON c.id=pc.option_id
                            WHERE pc.product_id=? AND c.is_active=1 ORDER BY c.kind,c.label''',(row['id'],)).fetchall()
    attrs = db.execute('''SELECT d.name AS attribute,o.value FROM product_attribute_selections ps
                          JOIN attribute_options o ON o.id=ps.option_id
                          JOIN attribute_definitions d ON d.id=o.attribute_definition_id
                          WHERE ps.product_id=? AND o.is_active=1 ORDER BY d.name,o.value''',(row['id'],)).fetchall()
    owner = db.execute('SELECT id,username,avatar_url FROM users WHERE id=?',(row['owner_id'],)).fetchone() if row['owner_id'] else None
    context = db.execute('SELECT photographed_at,description_mode,photo_latitude,photo_longitude,production_year,production_year_end FROM product_context WHERE product_id=?', (row['id'],)).fetchone()
    descriptions = {
        entry['position']: json.loads(entry['details'])
        for entry in db.execute('SELECT position, details FROM product_descriptions WHERE product_id=?', (row['id'],))
    }
    return {
        'subtype': next((item['value'] for item in attrs if item['attribute'] == 'Subtype'), None),
        'description': descriptions.get(-1),
        'parts': serialize_parts(db, row['id'], include_part_ids, descriptions),
        'description_mode': context['description_mode'] if context else None,
        'production_year_end': context['production_year_end'] if context else None,
        'production_year': context['production_year'] if context else None,
        'photo_latitude': context['photo_latitude'] if context else None,
        'photo_longitude': context['photo_longitude'] if context else None,
        'photographed_at': context['photographed_at'] if context else '',
        'id':row['id'], 'name':row['name'],
        'author':dict(owner) if owner else None,
        'product_type':row['product_type'],
        'cultural_story':row['cultural_story'],
        'location':{'place_name':row['origin_name'],
                    'latitude':row['latitude'],'longitude':row['longitude']},
        'images':[dict(img) for img in images],
        'materials':[c['label'] for c in choices if c['kind']=='material'],
        'techniques':[c['label'] for c in choices if c['kind']=='technique'],
        'production_process':[c['label'] for c in choices if c['kind']=='process'],
        'attributes':[dict(a) for a in attrs],
        'created_at':row['created_at'],
    }

@router.get('/product-types')
def list_product_types(db: Annotated[Database, Depends(get_db)]):
    rows = db.execute("""
        SELECT pt.id,pt.name,c.category,c.home_group FROM product_types pt
        LEFT JOIN custom_product_types c ON c.type_id=pt.id ORDER BY pt.id
    """)
    return [product_type_entry(row) for row in rows]


def product_type_entry(row):
    name = row['name']
    category, turkish, _ = TYPE_NAV.get(name, ('Other', name, ()))
    return {'id': row['id'], 'name': name, 'category': row['category'] or category,
            'home_group': row['home_group'] or HOME_LIVING_GROUPS.get(name),
            'is_custom': row['category'] is not None,
            'label': f'{name} ({turkish})' if turkish != name else name}


class NewProductType(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    category: str = Field(max_length=80)
    home_group: str | None = Field(default=None, max_length=80)

    @field_validator('name', mode='before')
    @classmethod
    def trim_name(cls, value):
        return ' '.join(value.split()) if isinstance(value, str) else value


@router.post('/product-types', status_code=201)
def create_product_type(data: NewProductType, db: Annotated[Database, Depends(get_db)],
                        user: Annotated[dict, Depends(current_user)]):
    if data.category not in {entry[0] for entry in TYPE_NAV.values()}:
        raise HTTPException(422, 'Select an existing category')
    if data.home_group is not None and data.home_group not in HOME_LIVING_GROUPS.values():
        raise HTTPException(422, 'Select an existing product group')
    if (data.category == 'Home and Living') != (data.home_group is not None):
        raise HTTPException(422, 'Choose a product group for Home and Living')
    row = db.execute("""
        INSERT INTO product_types(name) VALUES(?) ON CONFLICT DO NOTHING RETURNING id,name
    """, (data.name,)).fetchone()
    if row is None:
        existing = db.execute("""
            SELECT pt.id,pt.name,c.category,c.home_group FROM product_types pt
            LEFT JOIN custom_product_types c ON c.type_id=pt.id WHERE lower(pt.name)=lower(?)
        """, (data.name,)).fetchone()
        entry = product_type_entry(existing)
        if entry['category'] != data.category or entry['home_group'] != data.home_group:
            raise HTTPException(409, 'This product type name is already used in another category or group')
        return entry
    db.execute('INSERT INTO custom_product_types(type_id,category,home_group) VALUES(?,?,?)',
               (row['id'], data.category, data.home_group))
    db.executemany("INSERT INTO choice_options(product_type_id,kind,label) VALUES(?,?,'Unknown / Unverified')",
                   [(row['id'], kind) for kind in ('material', 'technique', 'process')])
    db.commit()
    return product_type_entry({**dict(row), 'category': data.category, 'home_group': data.home_group})


@router.get('/catalog-colors')
def catalog_colors():
    return PHYSICAL_OPTIONS['colors']


@router.get('/products')
def list_products(
    db: Annotated[Database, Depends(get_db)],
    q: str | None = Query(default=None, max_length=100),
    product_type: str | None = None,
    location: str | None = Query(default=None,max_length=100),
    photographed_at: str | None = Query(default=None, max_length=200),
    photo_pin: Literal['with_pin', 'without_pin'] | None = None,
    material: str | None = Query(default=None,max_length=100),
    technique: str | None = Query(default=None,max_length=100),
    category: str | None = Query(default=None, max_length=100),
    color: str | None = Query(default=None, max_length=60),
    tag: str | None = Query(default=None, max_length=40),
    year_from: int | None = Query(default=None, ge=-10000, le=3000),
    year_to: int | None = Query(default=None, ge=-10000, le=3000),
    sort: Literal['relevance','newest','oldest','explore'] = 'relevance',
    seed: int = Query(default=1,ge=0,le=2147483647),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    filters = ["p.status='published'",'p.is_deleted=0']
    params: list[str | int] = []
    q = q.strip() if q else None
    if q:
        term = normalized(q)
        phrase = SEARCH_ALIASES.get(term)
        matches = []
        for query in dict.fromkeys([q, *([phrase] if phrase else [])]):
            matches.append(f'''({search_sql('p.name')} LIKE ? ESCAPE '!' OR {search_sql('p.cultural_story')} LIKE ? ESCAPE '!'
            OR {search_sql('p.origin_name')} LIKE ? ESCAPE '!' OR {search_sql('pt.name')} LIKE ? ESCAPE '!'
            OR EXISTS(SELECT 1 FROM product_choices pc JOIN choice_options c ON c.id=pc.option_id
               WHERE pc.product_id=p.id AND c.is_active=1 AND {search_sql('c.label')} LIKE ? ESCAPE '!')
            OR EXISTS(SELECT 1 FROM product_attribute_selections pas
               JOIN attribute_options ao ON ao.id=pas.option_id
               WHERE pas.product_id=p.id AND ao.is_active=1 AND {search_sql('ao.value')} LIKE ? ESCAPE '!')
            OR EXISTS(SELECT 1 FROM product_parts pp WHERE pp.product_id=p.id AND {search_sql('pp.name')} LIKE ? ESCAPE '!')
            OR EXISTS(SELECT 1 FROM product_part_choices pc JOIN choice_options c ON c.id=pc.option_id
               WHERE pc.product_id=p.id AND c.is_active=1 AND {search_sql('c.label')} LIKE ? ESCAPE '!')
            OR EXISTS(SELECT 1 FROM product_part_attributes pa JOIN attribute_options ao ON ao.id=pa.option_id
               WHERE pa.product_id=p.id AND ao.is_active=1 AND {search_sql('ao.value')} LIKE ? ESCAPE '!')
            OR EXISTS(SELECT 1 FROM product_context ctx WHERE ctx.product_id=p.id AND {search_sql('ctx.photographed_at')} LIKE ? ESCAPE '!'))''')
            params.extend([contains(query)] * 10)
        matched_types = [
            name for name, (category, turkish, aliases) in TYPE_NAV.items()
            if term in {normalized(label) for label in (category, turkish, *aliases)}
        ]
        if matched_types:
            placeholders = ','.join('?' for _ in matched_types)
            matches.append(f'pt.name IN ({placeholders})')
            params.extend(matched_types)
        filters.append('(' + ' OR '.join(matches) + ')')
    if category:
        category_types = [name for name, (family, _, _) in TYPE_NAV.items()
                          if normalized(family) == normalized(category)]
        if not category_types:
            return []
        placeholders = ','.join('?' for _ in category_types)
        filters.append(f'''(pt.name IN ({placeholders}) OR EXISTS (
            SELECT 1 FROM custom_product_types c WHERE c.type_id=pt.id AND lower(c.category)=lower(?)
        ))''')
        params.extend([*category_types, category])
    if product_type:
        filters.append('LOWER(pt.name)=LOWER(?)')
        params.append(product_type)
    if location:
        filters.append(f"{search_sql('p.origin_name')} LIKE ? ESCAPE '!'")
        params.append(contains(location))
    if photographed_at and photographed_at.strip():
        filters.append(f"""EXISTS(SELECT 1 FROM product_context ctx
            WHERE ctx.product_id=p.id AND {search_sql('ctx.photographed_at')} LIKE ? ESCAPE '!')""")
        params.append(contains(photographed_at.strip()))
    if photo_pin:
        coordinates = ('ctx.photo_latitude IS NOT NULL AND ctx.photo_longitude IS NOT NULL'
                       if photo_pin == 'with_pin'
                       else '(ctx.photo_latitude IS NULL OR ctx.photo_longitude IS NULL)')
        filters.append(f"""EXISTS(SELECT 1 FROM product_context ctx
            WHERE ctx.product_id=p.id AND TRIM(ctx.photographed_at) <> ''
            AND {search_sql('ctx.photographed_at')} <> 'unknown / unverified' AND {coordinates})""")
    for kind,value in [('material',material),('technique',technique)]:
        if value:
            filters.append('''(EXISTS(SELECT 1 FROM product_choices pc JOIN choice_options c
                 ON c.id=pc.option_id WHERE pc.product_id=p.id AND c.is_active=1 AND c.kind=? AND LOWER(c.label)=LOWER(?))
                 OR EXISTS(SELECT 1 FROM product_part_choices pc JOIN choice_options c
                 ON c.id=pc.option_id WHERE pc.product_id=p.id AND c.is_active=1 AND c.kind=? AND LOWER(c.label)=LOWER(?)))''')
            params.extend([kind,value,kind,value])
    if color:
        if isinstance(db, PostgresConnection):
            values = "jsonb_array_elements_text(CAST(d.details AS jsonb)->'colors') AS entry(value)"
        else:
            values = "json_each(d.details, '$.colors') AS entry"
        filters.append(f"""EXISTS(SELECT 1 FROM product_descriptions d, {values}
            WHERE d.product_id=p.id AND LOWER(entry.value)=LOWER(?))""")
        params.append(color.strip())
    if tag and tag.strip():
        if isinstance(db, PostgresConnection):
            tag_values = "jsonb_array_elements_text(CAST(d.details AS jsonb)->'tags') AS entry(value)"
        else:
            tag_values = "json_each(d.details, '$.tags') AS entry"
        filters.append(f"""EXISTS(SELECT 1 FROM product_descriptions d, {tag_values}
            WHERE d.product_id=p.id AND d.position=-1 AND entry.value=?)""")
        params.append(normalize_tag(tag))
    if year_from is not None and year_to is not None and year_from > year_to:
        raise HTTPException(422, 'From year must be before or equal to To year')
    if year_from is not None:
        filters.append('EXISTS(SELECT 1 FROM product_context ctx WHERE ctx.product_id=p.id AND COALESCE(ctx.production_year_end, ctx.production_year) >= ?)')
        params.append(year_from)
    if year_to is not None:
        filters.append('EXISTS(SELECT 1 FROM product_context ctx WHERE ctx.product_id=p.id AND ctx.production_year <= ?)')
        params.append(year_to)
    order = 'p.created_at ASC,p.id ASC' if sort=='oldest' else 'p.created_at DESC,p.id DESC'
    if sort=='explore':
        order = '((CAST(p.id AS BIGINT) * 1103515245 + p.id * p.id * 12345 + ?) & 2147483647),p.id'
        params.append(seed)
    if q and sort=='relevance':
        order = f"CASE WHEN {search_sql('p.name')} LIKE ? ESCAPE '!' THEN 0 ELSE 1 END, " + order
        params.append(contains(q))
    sql = f'''SELECT p.*,pt.name AS product_type FROM products p
              JOIN product_types pt ON pt.id=p.product_type_id
              WHERE {' AND '.join(filters)} ORDER BY {order} LIMIT ? OFFSET ?'''
    rows = db.execute(sql,[*params,limit,offset]).fetchall()
    return [serialize_product(row,db) for row in rows]

@router.get('/products/{product_id}')
def get_product(product_id: int, db: Annotated[Database, Depends(get_db)]):
    row = db.execute('''SELECT p.*,pt.name AS product_type FROM products p
                        JOIN product_types pt ON pt.id=p.product_type_id
                        WHERE p.id=? AND p.status='published' AND p.is_deleted=0''',
                     (product_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404,detail='Product not found')
    return serialize_product(row,db)

@router.get('/products/{product_id}/related')
def related_products(product_id: int, db: Annotated[Database, Depends(get_db)],
                     limit: int = Query(default=6, ge=1, le=7)):
    selected=db.execute("SELECT product_type_id FROM products WHERE id=? AND status='published' AND is_deleted=0",(product_id,)).fetchone()
    if selected is None:
        raise HTTPException(404,'Product not found')
    rows=db.execute('''SELECT p.*,pt.name AS product_type FROM products p
                       JOIN product_types pt ON pt.id=p.product_type_id
                       WHERE p.product_type_id=? AND p.id!=? AND p.status='published' AND p.is_deleted=0
                       ORDER BY p.created_at DESC,p.id DESC LIMIT ?''',(selected['product_type_id'],product_id,limit)).fetchall()
    return [serialize_product(row,db) for row in rows]
