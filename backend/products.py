"""Authenticated product creation, replacement, drafts and owner-only soft delete."""
from __future__ import annotations
from typing import Annotated, Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator, model_validator
from .db import get_db, Database, Row
from .auth import current_user
from .catalog import normalize_tag, serialize_product
from .type_fields import PHYSICAL_OPTIONS, TYPE_NAV

router = APIRouter(prefix='/api/v1', tags=['Product Management'])

class Origin(BaseModel):
    place_name: str = Field(default='', max_length=200)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    @model_validator(mode='after')
    def check_coordinates(self):
        if self.latitude is None or self.longitude is None:
            if self.place_name not in ('', 'Unknown / Unverified') or self.latitude is not None or self.longitude is not None:
                raise ValueError('Select a location or mark the origin as unverified')
        return self

    @field_validator('place_name')
    @classmethod
    def nonblank_place(cls, value):
        return ' '.join(value.split())

class ImageInput(BaseModel):
    image_url: str = Field(min_length=1, max_length=2000)
    caption: str | None = Field(default=None,max_length=500)
    source_name: str | None = Field(default=None,max_length=200)
    source_url: str | None = Field(default=None,max_length=2000)

    @field_validator('image_url')
    @classmethod
    def allowed_reference(cls, value):
        if not value.startswith(('/crafts/', '/media/', 'https://')):
            raise ValueError('Image references must be local paths or HTTPS URLs')
        return value

class Measurements(BaseModel):
    unit: Literal['mm', 'cm', 'm', 'in'] = 'cm'
    length: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    width: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    height: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    depth: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    thickness: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    diameter: float | None = Field(default=None, gt=0, allow_inf_nan=False)

    @model_validator(mode='after')
    def convert_inches(self):
        if self.unit == 'in':
            for field in ('length', 'width', 'height', 'depth', 'thickness', 'diameter'):
                value = getattr(self, field)
                if value is not None:
                    setattr(self, field, round(value * 2.54, 6))
            self.unit = 'cm'
        return self


class CustomMeasurement(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    value: float = Field(allow_inf_nan=False)
    unit: str = Field(min_length=1, max_length=24)

    @field_validator('name', 'unit', mode='before')
    @classmethod
    def normalize_text(cls, value):
        return ' '.join(value.split()) if isinstance(value, str) else value


class Description(BaseModel):
    form: Literal['2D', '3D'] | None = None
    colors: list[Annotated[str, Field(min_length=1, max_length=60)]] = Field(default_factory=list, max_length=20)
    textures: list[str] = Field(default_factory=list, max_length=10)
    tools: list[str] = Field(default_factory=list, max_length=20)
    measurements: Measurements | None = None
    tags: list[Annotated[str, Field(min_length=1, max_length=40)]] = Field(default_factory=list, max_length=12)
    custom_measurements: list[CustomMeasurement] = Field(default_factory=list, max_length=20)
    other_details: dict[
        Annotated[str, Field(min_length=1, max_length=120)],
        Annotated[str, Field(max_length=200)],
    ] = Field(default_factory=dict, max_length=80)
    appearance: str = Field(default='', max_length=2000)
    process_observation: str = Field(default='', max_length=2000)
    story_relationship: Literal['personal', 'family', 'community', 'observed'] | None = None
    story_basis: Literal['firsthand', 'attributed', 'fictional'] | None = None

    @field_validator('other_details')
    @classmethod
    def clean_other_details(cls, details):
        return {key: text.strip() for key, text in details.items() if text.strip()}

    @field_validator('tags', mode='before')
    @classmethod
    def normalize_tags(cls, values):
        if not isinstance(values, list) or any(not isinstance(value, str) for value in values):
            return values
        return list(dict.fromkeys(normalize_tag(value) for value in values))

    @field_validator('custom_measurements')
    @classmethod
    def distinct_custom_measurements(cls, measurements):
        if len({item.name.casefold() for item in measurements}) != len(measurements):
            raise ValueError('Custom measurement names must be unique')
        return measurements

    @field_validator('textures', 'tools')
    @classmethod
    def validate_physical_options(cls, values, info):
        if len(values) != len(set(values)) or any(value not in PHYSICAL_OPTIONS[info.field_name] for value in values):
            raise ValueError('Select distinct catalog options')
        return values


class ProductionStep(BaseModel):
    title: str = Field(max_length=100)
    explanation: str = Field(max_length=1000)

    @field_validator('title', 'explanation')
    @classmethod
    def strip_whitespace(cls, value):
        return value.strip()


class CraftDescription(Description):
    custom_category: str = Field(default='', max_length=80)

    production_steps: list[ProductionStep] = Field(default_factory=list, max_length=20)


    @field_validator('custom_category', mode='before')
    @classmethod
    def trim_custom_category(cls, value):
        return value.strip() if isinstance(value, str) else value


class Selections(BaseModel):
    description: Description | None = None
    material_ids: list[int] = Field(default_factory=list, max_length=50)
    technique_ids: list[int] = Field(default_factory=list, max_length=50)
    production_process_ids: list[int] = Field(default_factory=list, max_length=50)
    attribute_option_ids: list[int] = Field(default_factory=list, max_length=50)

    @model_validator(mode='after')
    def check_duplicates(self):
        for field in ('material_ids', 'technique_ids', 'production_process_ids', 'attribute_option_ids'):
            values = getattr(self, field)
            if len(values) != len(set(values)):
                raise ValueError(f'Duplicate selections in {field}')
        return self


class CraftPart(Selections):
    name: str = Field(min_length=1, max_length=80)

    @field_validator('name', mode='before')
    @classmethod
    def normalize_name(cls, value):
        return ' '.join(value.split()) if isinstance(value, str) else value


class CraftInput(Selections):
    description: CraftDescription | None = None
    name: str = Field(default='',max_length=100)
    product_type_id: int = Field(ge=1)
    cultural_story: str = Field(default='',max_length=5000)
    location: Origin = Field(default_factory=Origin)
    images: list[ImageInput] = Field(default_factory=list,max_length=10)
    description_mode: Literal['whole', 'parts'] | None = None
    production_year_end: int | None = Field(default=None, ge=-10000, le=3000)
    production_year: int | None = Field(default=None, ge=-10000, le=3000)
    photo_latitude: float | None = Field(default=None, ge=-90, le=90)
    photo_longitude: float | None = Field(default=None, ge=-180, le=180)
    photographed_at: str = Field(default='', max_length=200)
    parts: list[CraftPart] = Field(default_factory=list, max_length=20)
    status: Literal['draft','published']
    cover_index: int = 0

    @field_validator('name', 'cultural_story')
    @classmethod
    def nonblank_text(cls, value):
        return value.strip()

    @model_validator(mode='after')
    def check_cover_and_duplicates(self):
        if not 0 <= self.cover_index < max(1, len(self.images)):
            raise ValueError('Invalid cover image index')
        if self.production_year_end is not None and (
            self.production_year is None or self.production_year_end < self.production_year
        ):
            raise ValueError('Enter a start year before or equal to the end year')
        if (self.photo_latitude is None) != (self.photo_longitude is None):
            raise ValueError('Photographed location requires both coordinates')
        if self.photo_latitude is not None and not self.photographed_at.strip():
            raise ValueError('Photographed location requires a place name')
        if self.description_mode == 'whole' and self.parts:
            raise ValueError('Whole craft descriptions cannot include parts')
        if self.status == 'published':
            if self.description and any(
                not (step.title and step.explanation) for step in self.description.production_steps
            ):
                raise ValueError('Each production step needs a title and an explanation')
            if not (self.name and self.images and self.location.place_name):
                raise ValueError('Publishing requires a name, photograph and origin')
            if self.description_mode and not self.photographed_at.strip():
                raise ValueError('Publishing requires the photographed location')
            if self.description_mode == 'parts' and not self.parts:
                raise ValueError('Add at least one part before publishing')
            if self.description_mode != 'parts' and not self.cultural_story:
                raise ValueError('Publishing a whole craft requires a cultural story')
        for field in ('material_ids', 'technique_ids', 'production_process_ids'):
            if self.status == 'published' and not any(getattr(item, field) for item in (self, *self.parts)):
                raise ValueError(f'Missing required selections: {field}')
        if len({part.name.casefold() for part in self.parts}) != len(self.parts):
            raise ValueError('Part names must be unique within a craft')
        return self

def check_type_and_selections(db:Database, craft:CraftInput):
    product_type = db.execute("""SELECT pt.name,c.category FROM product_types pt
                              LEFT JOIN custom_product_types c ON c.type_id=pt.id WHERE pt.id=?""",
                              (craft.product_type_id,)).fetchone()
    if product_type is None:
        raise HTTPException(422, 'Unknown Product Type')
    if craft.description and craft.description.custom_category:
        if (product_type['category'] or TYPE_NAV.get(product_type['name'], (None,))[0]) != 'Other':
            raise HTTPException(422, 'Custom category names require the Other category')
    for selections in (craft, *craft.parts):
        check_selections(db, craft.product_type_id, selections)


def check_selections(db: Database, type_id: int, selections: Selections):
    for kind,values in [('material',selections.material_ids),('technique',selections.technique_ids),('process',selections.production_process_ids)]:
        for option_id in values:
            if db.execute('''SELECT 1 FROM choice_options WHERE id=? AND kind=?
                             AND is_active=1 AND (product_type_id=? OR (product_type_id IS NULL AND kind='process'))''',
                          (option_id,kind,type_id)).fetchone() is None:
                raise HTTPException(422,f'Invalid {kind} option for this Product Type')
    for option_id in selections.attribute_option_ids:
        if db.execute('''SELECT 1 FROM attribute_options o
                         JOIN attribute_definitions d ON d.id=o.attribute_definition_id
                         WHERE o.id=? AND o.is_active=1 AND d.product_type_id=?''',
                      (option_id,type_id)).fetchone() is None:
            raise HTTPException(422,'Invalid attribute option for this Product Type')

def replace_children(db:Database, product_id:int, craft:CraftInput):
    db.execute('DELETE FROM product_images WHERE product_id=?',(product_id,))
    db.execute('DELETE FROM product_choices WHERE product_id=?',(product_id,))
    db.execute('DELETE FROM product_attribute_selections WHERE product_id=?',(product_id,))
    db.executemany('''INSERT INTO product_images(product_id,image_url,sort_order,is_cover,caption,source_name,source_url)
                      VALUES(?,?,?,?,?,?,?)''', [
        (product_id,image.image_url,i,int(i==craft.cover_index),image.caption,image.source_name,image.source_url)
        for i,image in enumerate(craft.images)])
    all_choices=craft.material_ids+craft.technique_ids+craft.production_process_ids
    db.executemany('INSERT INTO product_choices(product_id,option_id) VALUES(?,?)',
                   [(product_id,option_id) for option_id in all_choices])
    db.executemany('INSERT INTO product_attribute_selections(product_id,option_id) VALUES(?,?)',
                   [(product_id,option_id) for option_id in craft.attribute_option_ids])

    db.execute('DELETE FROM product_context WHERE product_id=?', (product_id,))
    if craft.photographed_at.strip() or craft.description_mode or craft.production_year is not None:
        db.execute('INSERT INTO product_context(product_id,photographed_at,description_mode,photo_latitude,photo_longitude,production_year,production_year_end) VALUES(?,?,?,?,?,?,?)',
                   (product_id, craft.photographed_at.strip(), craft.description_mode, craft.photo_latitude, craft.photo_longitude, craft.production_year, craft.production_year_end))
    db.execute('DELETE FROM product_descriptions WHERE product_id=?', (product_id,))
    db.executemany(
        'INSERT INTO product_descriptions(product_id,position,details) VALUES(?,?,?)',
        [(product_id, position, item.description.model_dump_json(exclude_defaults=True))
         for position, item in enumerate((craft, *craft.parts), start=-1)
         if item.description is not None],
    )
    db.execute('DELETE FROM product_parts WHERE product_id=?', (product_id,))
    for position, part in enumerate(craft.parts):
        db.execute('INSERT INTO product_parts(product_id,position,name) VALUES(?,?,?)',
                   (product_id, position, part.name))
        db.executemany('INSERT INTO product_part_choices(product_id,position,option_id) VALUES(?,?,?)',
                       [(product_id, position, option) for option in
                        part.material_ids + part.technique_ids + part.production_process_ids])
        db.executemany('INSERT INTO product_part_attributes(product_id,position,option_id) VALUES(?,?,?)',
                       [(product_id, position, option) for option in part.attribute_option_ids])


def load_own(db:Database,product_id:int,user_id:int):
    row=db.execute('''SELECT p.*, pt.name AS product_type FROM products p
                      JOIN product_types pt ON pt.id=p.product_type_id
                      WHERE p.id=? AND p.owner_id=? AND p.is_deleted=0''',(product_id,user_id)).fetchone()
    if row is None:
        raise HTTPException(404,'Product not found')
    return row

def serialize_own(row:Row,db:Database):
    data=serialize_product(row,db,include_part_ids=True)
    data['status']=row['status']
    data['product_type_id']=row['product_type_id']
    data['material_ids']=[r['option_id'] for r in db.execute('''SELECT pc.option_id FROM product_choices pc
        JOIN choice_options c ON c.id=pc.option_id WHERE pc.product_id=? AND c.is_active=1 AND c.kind='material' ''',(row['id'],))]
    data['technique_ids']=[r['option_id'] for r in db.execute('''SELECT pc.option_id FROM product_choices pc
        JOIN choice_options c ON c.id=pc.option_id WHERE pc.product_id=? AND c.is_active=1 AND c.kind='technique' ''',(row['id'],))]
    data['production_process_ids']=[r['option_id'] for r in db.execute('''SELECT pc.option_id FROM product_choices pc
        JOIN choice_options c ON c.id=pc.option_id WHERE pc.product_id=? AND c.is_active=1 AND c.kind='process' ''',(row['id'],))]
    data['attribute_option_ids']=[r['option_id'] for r in db.execute(
        '''SELECT ps.option_id FROM product_attribute_selections ps JOIN attribute_options ao ON ao.id=ps.option_id WHERE ps.product_id=? AND ao.is_active=1''',(row['id'],))]
    return data

@router.post('/products',status_code=201)
def create_product(craft:CraftInput,
                   user:Annotated[dict,Depends(current_user)],
                   db:Annotated[Database,Depends(get_db)]):
    check_type_and_selections(db,craft)
    try:
        row=db.execute('''INSERT INTO products(owner_id,name,product_type_id,cultural_story,origin_name,latitude,longitude,status)
                          VALUES(?,?,?,?,?,?,?,?) RETURNING id''',
                       (user['id'],craft.name.strip(),craft.product_type_id,craft.cultural_story.strip(),
                        craft.location.place_name.strip(),craft.location.latitude,craft.location.longitude,craft.status))
        product_id=row.fetchone()['id']
        replace_children(db,product_id,craft)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return {'id':product_id,'status':craft.status}

@router.get('/users/me/products')
def my_products(user:Annotated[dict,Depends(current_user)],
                db:Annotated[Database,Depends(get_db)]):
    rows=db.execute('''SELECT p.*,pt.name AS product_type FROM products p
                       JOIN product_types pt ON pt.id=p.product_type_id
                       WHERE p.owner_id=? AND p.is_deleted=0 ORDER BY p.id DESC''',(user['id'],)).fetchall()
    return [serialize_own(r,db) for r in rows]

@router.get('/users/me/products/{product_id}')
def my_product(product_id:int,user:Annotated[dict,Depends(current_user)],
               db:Annotated[Database,Depends(get_db)]):
    return serialize_own(load_own(db,product_id,user['id']),db)

@router.put('/users/me/products/{product_id}')
def replace_product(product_id:int,craft:CraftInput,user:Annotated[dict,Depends(current_user)],
                    db:Annotated[Database,Depends(get_db)]):
    old=load_own(db,product_id,user['id'])
    if old['status']=='published' and craft.status=='draft':
        raise HTTPException(422,'Published products cannot be unpublished')
    check_type_and_selections(db,craft)
    try:
        db.execute('''UPDATE products SET name=?,product_type_id=?,cultural_story=?,origin_name=?,
                      latitude=?,longitude=?,status=? WHERE id=? AND owner_id=?''',
                   (craft.name.strip(),craft.product_type_id,craft.cultural_story.strip(),
                    craft.location.place_name.strip(),craft.location.latitude,craft.location.longitude,
                    craft.status,product_id,user['id']))
        replace_children(db,product_id,craft)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return {'id':product_id,'status':craft.status}

@router.delete('/users/me/products/{product_id}',status_code=204)
def delete_product(product_id:int,user:Annotated[dict,Depends(current_user)],
                   db:Annotated[Database,Depends(get_db)]):
    load_own(db,product_id,user['id'])
    db.execute('UPDATE products SET is_deleted=1 WHERE id=? AND owner_id=?',(product_id,user['id']))
    db.commit()
