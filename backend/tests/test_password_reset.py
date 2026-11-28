from urllib.parse import urlparse,parse_qs
import pytest
from fastapi.testclient import TestClient
import backend.auth as auth
from backend.main import app

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setenv('INDIGENOUSCRAFT_DB_PATH',str(tmp_path/'db.sqlite'))
    with TestClient(app) as c:
        yield c

def test_reset_requires_config_and_invalid_token(client):
    assert client.post('/api/v1/auth/password-reset/request',json={'email':'someone@example.com'}).status_code==503
    assert client.post('/api/v1/auth/password-reset/confirm',json={'token':'invalid-reset-token-12345','password':'changed-password'}).status_code==400

def test_reset_mail_and_single_use(client,monkeypatch):
    monkeypatch.setenv('INDIGENOUSCRAFT_SMTP_HOST','fake.smtp.local')
    monkeypatch.setenv('INDIGENOUSCRAFT_SMTP_FROM','no-reply@example.com')
    sent=[]
    monkeypatch.setattr(auth,'_send_reset_email',lambda recipient,link: sent.append((recipient,link)))
    assert client.post('/api/v1/auth/register',json={'username':'alice','email':'alice@example.com','password':'original-password'}).status_code==201
    old=client.post('/api/v1/auth/login',json={'email':'alice@example.com','password':'original-password'}).json()['access_token']
    assert client.post('/api/v1/auth/password-reset/request',json={'email':'missing@example.com'}).status_code==202
    assert sent==[]
    assert client.post('/api/v1/auth/password-reset/request',json={'email':'alice@example.com'}).status_code==202
    assert len(sent)==1
    token=parse_qs(urlparse(sent[0][1]).query)['reset'][0]
    assert client.post('/api/v1/auth/password-reset/confirm',json={'token':token,'password':'updated-password'}).status_code==200
    assert client.post('/api/v1/auth/password-reset/confirm',json={'token':token,'password':'updated-password'}).status_code==400
    assert client.get('/api/v1/auth/me',headers={'Authorization':'Bearer '+old}).status_code==401
    assert client.post('/api/v1/auth/login',json={'email':'alice@example.com','password':'original-password'}).status_code==401
    assert client.post('/api/v1/auth/login',json={'email':'alice@example.com','password':'updated-password'}).status_code==200
