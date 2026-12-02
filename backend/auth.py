"""Email/password auth using salted scrypt and hashed, expiring bearer sessions."""
from __future__ import annotations
import hashlib
import hmac
import httpx
import secrets
from datetime import datetime, timedelta, timezone
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, EmailStr, Field, field_validator
from .db import get_db, Database, INTEGRITY_ERRORS

router = APIRouter(prefix='/api/v1/auth', tags=['Authentication'])
bearer = HTTPBearer(auto_error=False)

class Registration(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    email: EmailStr
    password: str = Field(min_length=8, max_length=256)

    @field_validator('username')
    @classmethod
    def valid_username(cls, value: str) -> str:
        if not all(char.isalnum() or char == '_' for char in value):
            raise ValueError('Use letters, numbers or underscores in your username.')
        return value

class Credentials(BaseModel):
    email: EmailStr
    password: str

def password_hash(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    value = hashlib.scrypt(password.encode('utf-8'), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return salt.hex() + ':' + value.hex()

def matches_password(password: str, saved: str) -> bool:
    try:
        salt_hex, digest_hex = saved.split(':', 1)
        candidate = password_hash(password, bytes.fromhex(salt_hex)).split(':')[1]
        return hmac.compare_digest(candidate, digest_hex)
    except (ValueError, TypeError):
        return False

def new_session(db: Database, user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    digest = hashlib.sha256(token.encode()).hexdigest()
    expiry = (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat()
    db.execute('INSERT INTO sessions(token_hash,user_id,expires_at) VALUES(?,?,?)', (digest,user_id,expiry))
    db.commit()
    return token

def current_user(db: Annotated[Database,Depends(get_db)],
                 credentials: Annotated[HTTPAuthorizationCredentials | None,Depends(bearer)]) -> dict:
    if credentials is None or credentials.scheme.lower()!='bearer':
        raise HTTPException(status_code=401,detail='Authentication required')
    digest = hashlib.sha256(credentials.credentials.encode()).hexdigest()
    row = db.execute('''SELECT u.id,u.username,u.email,u.is_admin,s.expires_at FROM sessions s
                        JOIN users u ON u.id=s.user_id WHERE s.token_hash=?''',(digest,)).fetchone()
    if row is None or datetime.fromisoformat(row['expires_at']) <= datetime.now(timezone.utc):
        raise HTTPException(status_code=401,detail='Invalid or expired session')
    return {'id':row['id'],'username':row['username'],'email':row['email'],'is_admin':bool(row['is_admin'])}

@router.post('/register', status_code=status.HTTP_201_CREATED)
def register(data: Registration, db: Annotated[Database,Depends(get_db)]):
    email = str(data.email).strip().lower()
    try:
        cursor = db.execute('INSERT INTO users(username,email,password_hash) VALUES(?,?,?) RETURNING id',
                            (data.username,email,password_hash(data.password)))
        user_id = cursor.fetchone()['id']
        db.commit()
    except INTEGRITY_ERRORS:
        db.rollback()
        raise HTTPException(status_code=409,detail='Username or email already exists')
    return {'id':user_id,'username':data.username,'email':email}

@router.post('/login')
def login(data: Credentials, db: Annotated[Database,Depends(get_db)]):
    row = db.execute('SELECT * FROM users WHERE LOWER(email)=LOWER(?)', (str(data.email).lower(),)).fetchone()
    if row is None or not matches_password(data.password,row['password_hash']):
        raise HTTPException(status_code=401,detail='Invalid credentials')
    token = new_session(db,row['id'])
    return {'access_token':token,'token_type':'bearer','expires_in':86400}

@router.post('/logout',status_code=204)
def logout(user: Annotated[dict,Depends(current_user)],
           credentials: Annotated[HTTPAuthorizationCredentials,Depends(bearer)],
           db: Annotated[Database,Depends(get_db)]):
    digest = hashlib.sha256(credentials.credentials.encode()).hexdigest()
    db.execute('DELETE FROM sessions WHERE token_hash=? AND user_id=?',(digest,user['id']))
    db.commit()

@router.get('/me')
def me(user: Annotated[dict,Depends(current_user)]):
    return user


class ResetRequest(BaseModel):
    email: EmailStr

class ResetConfirm(BaseModel):
    token: str = Field(min_length=20, max_length=300)
    password: str = Field(min_length=8,max_length=256)

def _send_reset_email(recipient:str, link:str) -> None:
    """Deliver a one-time link through the configured HTTPS or SMTP transport."""
    import os
    import smtplib
    from email.message import EmailMessage
    host=os.environ.get('INDIGENOUSCRAFT_SMTP_HOST')
    sender=os.environ.get('INDIGENOUSCRAFT_SMTP_FROM')
    api_key = os.environ.get('INDIGENOUSCRAFT_RESEND_API_KEY')
    subject = 'IndigenousCraft password reset'
    body = 'Use this one-time link within one hour to reset your password:\n' + link
    if api_key and sender:
        response = httpx.post(
            'https://api.resend.com/emails',
            headers={'Authorization': f'Bearer {api_key}'},
            json={'from': sender, 'to': [recipient], 'subject': subject, 'text': body},
            timeout=10,
        )
        response.raise_for_status()
        return
    if not host or not sender:
        raise RuntimeError('SMTP is not configured')
    port=int(os.environ.get('INDIGENOUSCRAFT_SMTP_PORT','587'))
    message=EmailMessage()
    message['From']=sender
    message['To']=recipient
    message['Subject']=subject
    message.set_content(body)
    with smtplib.SMTP(host,port,timeout=10) as client:
        client.starttls()
        username=os.environ.get('INDIGENOUSCRAFT_SMTP_USERNAME')
        password=os.environ.get('INDIGENOUSCRAFT_SMTP_PASSWORD')
        if username and password:
            client.login(username,password)
        client.send_message(message)

@router.post('/password-reset/request',status_code=202)
def request_reset(data:ResetRequest,db:Annotated[Database,Depends(get_db)]):
    import os
    transport = os.environ.get('INDIGENOUSCRAFT_RESEND_API_KEY') or os.environ.get('INDIGENOUSCRAFT_SMTP_HOST')
    if not transport or not os.environ.get('INDIGENOUSCRAFT_SMTP_FROM'):
        raise HTTPException(503,'Email service is not configured')
    row=db.execute('SELECT id FROM users WHERE LOWER(email)=LOWER(?)',(str(data.email).lower(),)).fetchone()
    if row:
        token=secrets.token_urlsafe(32)
        digest=hashlib.sha256(token.encode()).hexdigest()
        expiry=(datetime.now(timezone.utc)+timedelta(hours=1)).isoformat()
        db.execute('INSERT INTO password_reset_tokens(token_hash,user_id,expires_at) VALUES(?,?,?)',
                   (digest,row['id'],expiry))
        base=os.environ.get('INDIGENOUSCRAFT_FRONTEND_URL','http://localhost:5173').rstrip('/')
        link=base+'/?reset='+token
        try:
            _send_reset_email(str(data.email).lower(),link)
            db.commit()
        except Exception:
            db.rollback()
            raise HTTPException(503,'Email delivery is temporarily unavailable')
    return {'message':'If the account exists, a reset message has been sent'}

@router.post('/password-reset/confirm')
def confirm_reset(data:ResetConfirm,db:Annotated[Database,Depends(get_db)]):
    digest=hashlib.sha256(data.token.encode()).hexdigest()
    row=db.execute('SELECT user_id,expires_at,used FROM password_reset_tokens WHERE token_hash=?',(digest,)).fetchone()
    if row is None or row['used'] or datetime.fromisoformat(row['expires_at'])<=datetime.now(timezone.utc):
        raise HTTPException(400,'Invalid or expired reset token')
    db.execute('UPDATE users SET password_hash=? WHERE id=?',(password_hash(data.password),row['user_id']))
    db.execute('UPDATE password_reset_tokens SET used=1 WHERE token_hash=?',(digest,))
    db.execute('DELETE FROM sessions WHERE user_id=?',(row['user_id'],))
    db.commit()
    return {'message':'Password changed successfully'}
