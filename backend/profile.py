"""Public profile (published crafts only) and editable self profile."""
import sqlite3
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from .auth import current_user
from .db import get_db
from .catalog import serialize_product

router=APIRouter(prefix='/api/v1/users',tags=['User Profiles'])

class ProfilePatch(BaseModel):
    bio: str | None = Field(default=None,max_length=300)
    avatar_url: str | None = Field(default=None,max_length=2000)

    @field_validator('avatar_url')
    @classmethod
    def safe_avatar(cls,value):
        if value is not None and value != '' and not value.startswith(('/media/','https://')):
            raise ValueError('Avatar must be a local media path or HTTPS URL')
        return value or None

@router.get('/me')
def my_profile(user:Annotated[dict,Depends(current_user)],db:Annotated[sqlite3.Connection,Depends(get_db)]):
    row=db.execute('SELECT id,username,email,bio,avatar_url FROM users WHERE id=?',(user['id'],)).fetchone()
    return dict(row)

@router.patch('/me')
def update_profile(data:ProfilePatch,user:Annotated[dict,Depends(current_user)],
                   db:Annotated[sqlite3.Connection,Depends(get_db)]):
    db.execute('UPDATE users SET bio=?,avatar_url=? WHERE id=?',(data.bio,data.avatar_url,user['id']))
    db.commit()
    return my_profile(user,db)

@router.get('/{user_id}')
def public_profile(user_id:int,db:Annotated[sqlite3.Connection,Depends(get_db)]):
    user=db.execute('SELECT id,username,bio,avatar_url FROM users WHERE id=?',(user_id,)).fetchone()
    if not user:
        raise HTTPException(404,'User not found')
    products=db.execute('''SELECT p.*,pt.name AS product_type FROM products p
                           JOIN product_types pt ON pt.id=p.product_type_id
                           WHERE p.owner_id=? AND p.status='published' AND p.is_deleted=0
                           ORDER BY p.id DESC''',(user_id,)).fetchall()
    return {**dict(user),'products':[serialize_product(product,db) for product in products]}
