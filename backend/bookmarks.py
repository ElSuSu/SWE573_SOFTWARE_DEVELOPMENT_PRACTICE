"""Private bookmarks for authenticated users; published products only."""
import sqlite3
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from .auth import current_user
from .db import get_db
from .catalog import serialize_product

router=APIRouter(prefix='/api/v1/users/me/bookmarks',tags=['Bookmarks'])

@router.get('')
def list_bookmarks(user:Annotated[dict,Depends(current_user)],
                   db:Annotated[sqlite3.Connection,Depends(get_db)]):
    rows=db.execute('''SELECT p.*,pt.name AS product_type FROM bookmarks b
                       JOIN products p ON p.id=b.product_id
                       JOIN product_types pt ON pt.id=p.product_type_id
                       WHERE b.user_id=? AND p.status='published' AND p.is_deleted=0
                       ORDER BY b.created_at DESC,b.product_id DESC''',(user['id'],)).fetchall()
    return [serialize_product(r,db) for r in rows]

@router.post('/{product_id}',status_code=201)
def add_bookmark(product_id:int,user:Annotated[dict,Depends(current_user)],
                 db:Annotated[sqlite3.Connection,Depends(get_db)]):
    if not db.execute('SELECT 1 FROM products WHERE id=? AND status=\'published\' AND is_deleted=0',(product_id,)).fetchone():
        raise HTTPException(404,'Published product not found')
    db.execute('INSERT OR IGNORE INTO bookmarks(user_id,product_id) VALUES(?,?)',(user['id'],product_id))
    db.commit()
    return {'product_id':product_id,'saved':True}

@router.delete('/{product_id}',status_code=204)
def remove_bookmark(product_id:int,user:Annotated[dict,Depends(current_user)],
                    db:Annotated[sqlite3.Connection,Depends(get_db)]):
    db.execute('DELETE FROM bookmarks WHERE user_id=? AND product_id=?',(user['id'],product_id))
    db.commit()
