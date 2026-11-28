"""Authenticated product creation, replacement, drafts and owner-only soft delete."""
from __future__ import annotations
import sqlite3
from typing import Annotated, Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator, model_validator
from .db import get_db
from .auth import current_user
from .catalog import serialize_product

router = APIRouter(prefix='/api/v1', tags=['Product Management'])

class Origin(BaseModel):
    place_name: str = Field(min_length=1, max_length=200)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    @field_validator('place_name')
    @classmethod
    def nonblank_place(cls, value):
        cleaned = ' '.join(value.split())
        if not cleaned:
            raise ValueError('Origin is required')
        return cleaned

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

class CraftInput(BaseModel):
    name: str = Field(min_length=1,max_length=100)
    product_type_id: int = Field(ge=1)
    cultural_story: str = Field(min_length=1,max_length=5000)
    location: Origin
    images: list[ImageInput] = Field(min_length=1,max_length=10)
    material_ids: list[int] = Field(min_length=1)
    technique_ids: list[int] = Field(min_length=1)
    production_process_ids: list[int] = Field(min_length=1)
    attribute_option_ids: list[int] = Field(default_factory=list)
    status: Literal['draft','published']
    cover_index: int = 0

    @field_validator('name', 'cultural_story')
    @classmethod
    def nonblank_text(cls, value):
        cleaned = value.strip()
        if not cleaned:
            raise ValueError('Text cannot be blank')
        return cleaned

    @model_validator(mode='after')
    def check_cover_and_duplicates(self):
        if not 0 <= self.cover_index < len(self.images):
            raise ValueError('Invalid cover image index')
        for field in ('material_ids','technique_ids','production_process_ids','attribute_option_ids'):
            values=getattr(self,field)
            if len(values)!=len(set(values)):
                raise ValueError(f'Duplicate selections in {field}')
        return self

def check_type_and_selections(db:sqlite3.Connection, craft:CraftInput):
    if not db.execute('SELECT 1 FROM product_types WHERE id=?',(craft.product_type_id,)).fetchone():
        raise HTTPException(422,'Unknown Product Type')
    for kind,values in [('material',craft.material_ids),('technique',craft.technique_ids),('process',craft.production_process_ids)]:
        for option_id in values:
            if db.execute('''SELECT 1 FROM choice_options WHERE id=? AND kind=?
                             AND is_active=1 AND (product_type_id=? OR (product_type_id IS NULL AND kind='process'))''',
                          (option_id,kind,craft.product_type_id)).fetchone() is None:
                raise HTTPException(422,f'Invalid {kind} option for this Product Type')
    for option_id in craft.attribute_option_ids:
        if db.execute('''SELECT 1 FROM attribute_options o
                         JOIN attribute_definitions d ON d.id=o.attribute_definition_id
                         WHERE o.id=? AND o.is_active=1 AND d.product_type_id=?''',
                      (option_id,craft.product_type_id)).fetchone() is None:
            raise HTTPException(422,'Invalid attribute option for this Product Type')

def replace_children(db:sqlite3.Connection, product_id:int, craft:CraftInput):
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

def load_own(db:sqlite3.Connection,product_id:int,user_id:int):
    row=db.execute('''SELECT p.*, pt.name AS product_type FROM products p
                      JOIN product_types pt ON pt.id=p.product_type_id
                      WHERE p.id=? AND p.owner_id=? AND p.is_deleted=0''',(product_id,user_id)).fetchone()
    if row is None:
        raise HTTPException(404,'Product not found')
    return row

def serialize_own(row:sqlite3.Row,db:sqlite3.Connection):
    data=serialize_product(row,db)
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
                   db:Annotated[sqlite3.Connection,Depends(get_db)]):
    check_type_and_selections(db,craft)
    try:
        row=db.execute('''INSERT INTO products(owner_id,name,product_type_id,cultural_story,origin_name,latitude,longitude,status)
                          VALUES(?,?,?,?,?,?,?,?)''',
                       (user['id'],craft.name.strip(),craft.product_type_id,craft.cultural_story.strip(),
                        craft.location.place_name.strip(),craft.location.latitude,craft.location.longitude,craft.status))
        product_id=row.lastrowid
        replace_children(db,product_id,craft)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return {'id':product_id,'status':craft.status}

@router.get('/users/me/products')
def my_products(user:Annotated[dict,Depends(current_user)],
                db:Annotated[sqlite3.Connection,Depends(get_db)]):
    rows=db.execute('''SELECT p.*,pt.name AS product_type FROM products p
                       JOIN product_types pt ON pt.id=p.product_type_id
                       WHERE p.owner_id=? AND p.is_deleted=0 ORDER BY p.id DESC''',(user['id'],)).fetchall()
    return [serialize_own(r,db) for r in rows]

@router.get('/users/me/products/{product_id}')
def my_product(product_id:int,user:Annotated[dict,Depends(current_user)],
               db:Annotated[sqlite3.Connection,Depends(get_db)]):
    return serialize_own(load_own(db,product_id,user['id']),db)

@router.put('/users/me/products/{product_id}')
def replace_product(product_id:int,craft:CraftInput,user:Annotated[dict,Depends(current_user)],
                    db:Annotated[sqlite3.Connection,Depends(get_db)]):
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
                   db:Annotated[sqlite3.Connection,Depends(get_db)]):
    load_own(db,product_id,user['id'])
    db.execute('UPDATE products SET is_deleted=1 WHERE id=? AND owner_id=?',(product_id,user['id']))
    db.commit()
