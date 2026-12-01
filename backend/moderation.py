"""Minimal report-based moderation with durable soft hiding and auditable resolution."""
from datetime import datetime,timezone
from typing import Annotated,Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel,Field
from .auth import current_user
from .db import get_db, Database, INTEGRITY_ERRORS

router=APIRouter(prefix='/api/v1/moderation',tags=['Moderation'])

class NewReport(BaseModel):
    subject_type: Literal['product','attribute_option','choice_option','contribution']
    subject_id: int = Field(ge=1)
    reason: str = Field(min_length=5,max_length=1000)

class Decision(BaseModel):
    action: Literal['dismiss','hide']

def require_admin(user:Annotated[dict,Depends(current_user)]) -> dict:
    if not user['is_admin']:
        raise HTTPException(403,'Administrator privileges required')
    return user

def valid_subject(db:Database,subject_type:str,subject_id:int)->bool:
    if subject_type=='product':
        return db.execute("SELECT 1 FROM products WHERE id=? AND status='published' AND is_deleted=0",(subject_id,)).fetchone() is not None
    if subject_type == 'contribution':
        return db.execute("""
            SELECT 1 FROM craft_contributions c JOIN products p ON p.id=c.product_id
            WHERE c.id=? AND c.is_deleted=0 AND p.status='published' AND p.is_deleted=0
        """, (subject_id,)).fetchone() is not None
    table = {'choice_option':'choice_options','attribute_option':'attribute_options'}[subject_type]
    return db.execute(f'SELECT 1 FROM {table} WHERE id=? AND is_active=1',(subject_id,)).fetchone() is not None

@router.post('/reports',status_code=201)
def report_content(data:NewReport,user:Annotated[dict,Depends(current_user)],
                   db:Annotated[Database,Depends(get_db)]):
    reason=data.reason.strip()
    if len(reason)<5:
        raise HTTPException(422,'Report reason must be at least five characters')
    if not valid_subject(db,data.subject_type,data.subject_id):
        raise HTTPException(404,'Subject not found or already hidden')
    if data.subject_type=='product':
        owned=db.execute('SELECT 1 FROM products WHERE id=? AND owner_id=?',
                         (data.subject_id,user['id'])).fetchone()
        if owned:
            raise HTTPException(422,'Users cannot report their own product')
    if data.subject_type == 'contribution':
        owned = db.execute('SELECT 1 FROM craft_contributions WHERE id=? AND author_id=?',
                           (data.subject_id, user['id'])).fetchone()
        if owned:
            raise HTTPException(422, 'Users cannot report their own contribution')
    try:
        row=db.execute('''INSERT INTO moderation_reports(reporter_id,subject_type,subject_id,reason)
                          VALUES(?,?,?,?) RETURNING id''',(user['id'],data.subject_type,data.subject_id,reason))
        report_id = row.fetchone()['id']
        db.commit()
        return {'id':report_id,'status':'pending'}
    except INTEGRITY_ERRORS:
        db.rollback()
        raise HTTPException(409,'You have already reported this item')

@router.get('/summary')
def moderation_summary(admin: Annotated[dict, Depends(require_admin)],
                       db: Annotated[Database, Depends(get_db)]):
    return {
        'users': db.execute('SELECT COUNT(*) AS total FROM users').fetchone()['total'],
        'published_crafts': db.execute("SELECT COUNT(*) AS total FROM products WHERE status='published' AND is_deleted=0").fetchone()['total'],
        'pending_reports': db.execute("SELECT COUNT(*) AS total FROM moderation_reports WHERE status='pending'").fetchone()['total'],
    }


@router.get('/reports')
def list_reports(admin:Annotated[dict,Depends(require_admin)],
                 db:Annotated[Database,Depends(get_db)],
                 status:Literal['pending','dismissed','actioned']='pending'):
    return [dict(r) for r in db.execute('''SELECT r.id,r.subject_type,r.subject_id,r.reason,r.status,r.created_at,
              c.product_id AS contribution_product_id,c.kind AS contribution_kind,
              c.body AS contribution_body
       FROM moderation_reports r LEFT JOIN craft_contributions c
            ON r.subject_type='contribution' AND r.subject_id=c.id
       WHERE r.status=? ORDER BY r.created_at,r.id''',(status,))]

@router.post('/reports/{report_id}/resolve')
def resolve_report(report_id:int,data:Decision,admin:Annotated[dict,Depends(require_admin)],
                   db:Annotated[Database,Depends(get_db)]):
    row=db.execute('SELECT * FROM moderation_reports WHERE id=?',(report_id,)).fetchone()
    if row is None:
        raise HTTPException(404,'Report not found')
    if row['status']!='pending':
        raise HTTPException(409,'Report already resolved')
    if data.action=='hide':
        if row['subject_type']=='product':
            db.execute('UPDATE products SET is_deleted=1 WHERE id=?',(row['subject_id'],))
        elif row['subject_type'] == 'contribution':
            db.execute('UPDATE craft_contributions SET is_deleted=1 WHERE id=?', (row['subject_id'],))
        else:
            table={'choice_option':'choice_options','attribute_option':'attribute_options'}[row['subject_type']]
            db.execute(f'UPDATE {table} SET is_active=0 WHERE id=?',(row['subject_id'],))
    db.execute('''UPDATE moderation_reports SET status=?,resolved_by=?,resolved_at=?
                  WHERE id=?''',('actioned' if data.action=='hide' else 'dismissed',
                                admin['id'],datetime.now(timezone.utc).isoformat(),report_id))
    db.commit()
    return {'id':report_id,'status':'actioned' if data.action=='hide' else 'dismissed'}
