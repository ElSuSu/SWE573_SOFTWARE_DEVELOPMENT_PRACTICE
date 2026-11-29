"""Product-type-specific options: immediately shared inside their own type/attribute."""
from typing import Annotated, Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from .auth import current_user
from .db import get_db, Database
from .type_fields import HOME_LIVING_GROUPS, PART_ATTRIBUTES, PART_SUGGESTIONS, PHYSICAL_OPTIONS

router = APIRouter(prefix='/api/v1/product-types',tags=['Craft Options'])

class NewName(BaseModel):
    name: str = Field(min_length=1,max_length=80)

    @field_validator('name')
    @classmethod
    def normalized(cls,v):
        v=' '.join(v.split())
        if not v:
            raise ValueError('Name must not be blank')
        return v

class NewOption(BaseModel):
    value: str = Field(min_length=1,max_length=80)

    @field_validator('value')
    @classmethod
    def normalized(cls,v):
        v=' '.join(v.split())
        if not v:
            raise ValueError('Value must not be blank')
        return v

class NewChoice(NewName):
    kind: Literal['material','technique','process']

def ensure_type(db,type_id):
    if not db.execute('SELECT 1 FROM product_types WHERE id=?',(type_id,)).fetchone():
        raise HTTPException(404,'Product Type not found')

def require_editable_taxonomy(db, type_id):
    ensure_type(db, type_id)
    name = db.execute('SELECT name FROM product_types WHERE id=?', (type_id,)).fetchone()['name']
    if HOME_LIVING_GROUPS.get(name) == 'Home Textiles':
        raise HTTPException(403, 'Choose a catalog value for this product type')


@router.get('/{type_id}/options')
def options(type_id:int,db:Annotated[Database,Depends(get_db)]):
    ensure_type(db,type_id)
    choices=[dict(r) for r in db.execute('''SELECT id,kind,label FROM choice_options
        WHERE (product_type_id=? OR (kind='process' AND product_type_id IS NULL)) AND is_active=1
        ORDER BY kind,label''',(type_id,))]
    attributes=[]
    for definition in db.execute('SELECT id,name FROM attribute_definitions WHERE product_type_id=? ORDER BY name',(type_id,)).fetchall():
        options=[dict(r) for r in db.execute('SELECT id,value FROM attribute_options WHERE attribute_definition_id=? AND is_active=1 ORDER BY value',(definition['id'],))]
        attributes.append({'id':definition['id'],'name':definition['name'],'options':options})
    name = db.execute('SELECT name FROM product_types WHERE id=?', (type_id,)).fetchone()['name']
    return {'product_type_id':type_id,'choices':choices,'attributes':attributes,
            'part_suggestions':PART_SUGGESTIONS.get(name, ()),
            'part_attributes':PART_ATTRIBUTES.get(name, {}),
            'physical_options':PHYSICAL_OPTIONS}

@router.post('/{type_id}/attributes',status_code=201)
def create_attribute(type_id:int,data:NewName,user:Annotated[dict,Depends(current_user)],
                     db:Annotated[Database,Depends(get_db)]):
    require_editable_taxonomy(db,type_id)
    db.execute('INSERT INTO attribute_definitions(product_type_id,name) VALUES(?,?) ON CONFLICT DO NOTHING',(type_id,data.name))
    row=db.execute('SELECT id,name FROM attribute_definitions WHERE product_type_id=? AND LOWER(name)=LOWER(?)',(type_id,data.name)).fetchone()
    db.commit()
    return dict(row)

@router.post('/{type_id}/attributes/{attribute_id}/options',status_code=201)
def create_option(type_id:int,attribute_id:int,data:NewOption,
                  user:Annotated[dict,Depends(current_user)],
                  db:Annotated[Database,Depends(get_db)]):
    require_editable_taxonomy(db,type_id)
    if not db.execute('SELECT 1 FROM attribute_definitions WHERE id=? AND product_type_id=?',(attribute_id,type_id)).fetchone():
        raise HTTPException(404,'Attribute not found for this Product Type')
    db.execute('INSERT INTO attribute_options(attribute_definition_id,value) VALUES(?,?) ON CONFLICT DO NOTHING',(attribute_id,data.value))
    row=db.execute('SELECT id,value,is_active FROM attribute_options WHERE attribute_definition_id=? AND LOWER(value)=LOWER(?)',(attribute_id,data.value)).fetchone()
    if not row['is_active']:
        # Do not bypass an administrator's deactivation by entering the same value again.
        raise HTTPException(409,'This value has been removed by moderation')
    db.commit()
    return {'id':row['id'],'value':row['value']}

@router.post('/{type_id}/choices',status_code=201)
def create_choice(type_id:int,data:NewChoice,user:Annotated[dict,Depends(current_user)],
                  db:Annotated[Database,Depends(get_db)]):
    require_editable_taxonomy(db,type_id)
    db.execute('INSERT INTO choice_options(product_type_id,kind,label) VALUES(?,?,?) ON CONFLICT DO NOTHING',(type_id,data.kind,data.name))
    row=db.execute('''SELECT id,kind,label,is_active FROM choice_options WHERE product_type_id=?
                      AND kind=? AND LOWER(label)=LOWER(?)''',(type_id,data.kind,data.name)).fetchone()
    if not row['is_active']:
        db.rollback()
        raise HTTPException(409,'This value has been removed by moderation')
    db.commit()
    return {'id':row['id'],'kind':row['kind'],'label':row['label']}
