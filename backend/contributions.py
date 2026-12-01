from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, StringConstraints, model_validator

from .auth import current_user
from .db import Database, get_db

Kind = Literal['comment', 'story']
Body = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=5000)]
Db = Annotated[Database, Depends(get_db)]
User = Annotated[dict, Depends(current_user)]
router = APIRouter(prefix='/api/v1/products/{product_id}/contributions', tags=['Craft contributions'])


class ContributionInput(BaseModel):
    kind: Kind
    body: Body

    @model_validator(mode='after')
    def check_comment_length(self):
        if self.kind == 'comment' and len(self.body) > 1000:
            raise ValueError('Comments must be at most 1000 characters')
        return self


def require_public_craft(db: Database, product_id: int):
    row = db.execute(
        "SELECT id FROM products WHERE id=? AND status='published' AND is_deleted=0",
        (product_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(404, 'Craft not found')


@router.get('')
def list_contributions(product_id: int, db: Db, before: Annotated[int | None, Query(gt=0)] = None):
    require_public_craft(db, product_id)
    rows = db.execute("""
        SELECT c.id,c.author_id,u.username,c.kind,c.body,c.created_at
        FROM craft_contributions c JOIN users u ON u.id=c.author_id
        JOIN products p ON p.id=c.product_id
        WHERE c.product_id=? AND c.is_deleted=0 AND p.status='published' AND p.is_deleted=0
          AND c.id < COALESCE(?, 9223372036854775807)
        ORDER BY c.id DESC LIMIT 21
    """, (product_id, before)).fetchall()
    return {'items': [dict(row) for row in rows[:20]], 'next_before': rows[19]['id'] if len(rows) > 20 else None}


@router.post('', status_code=201)
def create_contribution(product_id: int, data: ContributionInput, db: Db, user: User):
    row = db.execute("""
        INSERT INTO craft_contributions(product_id,author_id,kind,body)
        SELECT id,?,?,? FROM products WHERE id=? AND status='published' AND is_deleted=0
        RETURNING id
    """, (user['id'], data.kind, data.body, product_id)).fetchone()
    if row is None:
        raise HTTPException(404, 'Craft not found')
    db.commit()
    return {'id': row['id']}


@router.put('/{contribution_id}')
def edit_contribution(product_id: int, contribution_id: int, data: ContributionInput, db: Db, user: User):
    row = db.execute("""
        UPDATE craft_contributions SET body=?
        WHERE id=? AND product_id=? AND author_id=? AND kind=? AND is_deleted=0
          AND EXISTS (SELECT 1 FROM products WHERE id=? AND status='published' AND is_deleted=0)
        RETURNING id
    """, (data.body, contribution_id, product_id, user['id'], data.kind, product_id)).fetchone()
    if row is None:
        raise HTTPException(404, 'Editable contribution not found')
    db.commit()
    return {'id': row['id']}


@router.delete('/{contribution_id}')
def delete_contribution(product_id: int, contribution_id: int, db: Db, user: User):
    row = db.execute("""
        UPDATE craft_contributions SET is_deleted=1
        WHERE id=? AND product_id=? AND author_id=? AND is_deleted=0
          AND EXISTS (SELECT 1 FROM products WHERE id=? AND status='published' AND is_deleted=0)
        RETURNING id
    """, (contribution_id, product_id, user['id'], product_id)).fetchone()
    if row is None:
        raise HTTPException(404, 'Removable contribution not found')
    db.commit()
    return {'id': row['id']}
