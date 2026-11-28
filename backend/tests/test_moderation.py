"""Integration tests: report decisions must not break stored craft references."""
import pytest
from fastapi.testclient import TestClient
from backend.db import open_db
from backend.main import app

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setenv('INDIGENOUSCRAFT_DB_PATH',str(tmp_path/'test.db'))
    with TestClient(app) as c:
        yield c

def login(client, username, email):
    response=client.post('/api/v1/auth/register',json={
        'username':username,'email':email,'password':'correct-password-123'
    })
    assert response.status_code==201,response.text
    response=client.post('/api/v1/auth/login',json={'email':email,'password':'correct-password-123'})
    assert response.status_code==200
    return {'Authorization':'Bearer '+response.json()['access_token']}

def test_reported_attribute_option_is_hidden_not_deleted(client):
    alice=login(client,'alice','alice@example.com')
    bob=login(client,'bob','bob@example.com')
    admin=login(client,'moderator','moderator@example.com')
    db=open_db()
    db.execute('UPDATE users SET is_admin=1 WHERE username=?',('moderator',))
    material=db.execute("SELECT id FROM choice_options WHERE product_type_id=1 AND kind='material' LIMIT 1").fetchone()['id']
    technique=db.execute("SELECT id FROM choice_options WHERE product_type_id=1 AND kind='technique' LIMIT 1").fetchone()['id']
    process=db.execute("SELECT id FROM choice_options WHERE kind='process' LIMIT 1").fetchone()['id']
    db.commit();db.close()
    response=client.post('/api/v1/product-types/1/attributes',json={'name':'Pattern'},headers=alice)
    assert response.status_code==201,response.text
    attribute_id=response.json()['id']
    response=client.post(f'/api/v1/product-types/1/attributes/{attribute_id}/options',
                         json={'value':'Diamond'},headers=alice)
    assert response.status_code==201,response.text
    option_id=response.json()['id']
    craft={
        'name':'Kilim with a Pattern','product_type_id':1,'cultural_story':'Traditional example',
        'location':{'place_name':'Anatolia','latitude':39,'longitude':33},
        'images':[{'image_url':'/crafts/kilim.jpg'}],
        'material_ids':[material],'technique_ids':[technique],
        'production_process_ids':[process],'attribute_option_ids':[option_id],'status':'published'
    }
    created=client.post('/api/v1/products',json=craft,headers=alice)
    assert created.status_code==201,created.text
    product_id=created.json()['id']
    assert client.get(f'/api/v1/products/{product_id}').json()['attributes'][0]['value']=='Diamond'
    assert client.get('/api/v1/moderation/reports',headers=alice).status_code==403
    report=client.post('/api/v1/moderation/reports',
                       json={'subject_type':'attribute_option','subject_id':option_id,'reason':'Inappropriate taxonomy'},headers=bob)
    assert report.status_code==201,report.text
    report_id=report.json()['id']
    assert client.post('/api/v1/moderation/reports',
                       json={'subject_type':'attribute_option','subject_id':option_id,'reason':'Duplicate'},headers=bob).status_code==409
    assert client.post(f'/api/v1/moderation/reports/{report_id}/resolve',json={'action':'hide'},headers=bob).status_code==403
    assert len(client.get('/api/v1/moderation/reports',headers=admin).json())==1
    acted=client.post(f'/api/v1/moderation/reports/{report_id}/resolve',json={'action':'hide'},headers=admin)
    assert acted.status_code==200,acted.text
    assert acted.json()['status']=='actioned'
    assert client.post(f'/api/v1/moderation/reports/{report_id}/resolve',json={'action':'hide'},headers=admin).status_code==409
    public=client.get(f'/api/v1/products/{product_id}')
    assert public.status_code==200
    assert public.json()['attributes']==[]
    values=client.get('/api/v1/product-types/1/options').json()['attributes']
    assert all(option['id'] != option_id for attribute in values for option in attribute['options'])
    assert client.post(f'/api/v1/product-types/1/attributes/{attribute_id}/options',
                       json={'value':'diamond'},headers=bob).status_code==409
    db=open_db()
    assert db.execute('SELECT is_active FROM attribute_options WHERE id=?',(option_id,)).fetchone()[0]==0
    assert db.execute('SELECT COUNT(*) FROM product_attribute_selections WHERE option_id=?',(option_id,)).fetchone()[0]==1
    db.close()

def test_reported_product_is_soft_hidden_and_ownership_enforced(client):
    alice=login(client,'alice','alice@example.com')
    bob=login(client,'bob','bob@example.com')
    admin=login(client,'admin','admin@example.com')
    db=open_db()
    db.execute("UPDATE users SET is_admin=1 WHERE username='admin'")
    material=db.execute("SELECT id FROM choice_options WHERE product_type_id=1 AND kind='material' LIMIT 1").fetchone()[0]
    technique=db.execute("SELECT id FROM choice_options WHERE product_type_id=1 AND kind='technique' LIMIT 1").fetchone()[0]
    process=db.execute("SELECT id FROM choice_options WHERE kind='process' LIMIT 1").fetchone()[0]
    db.commit();db.close()
    craft={'name':'Craft','product_type_id':1,'cultural_story':'Heritage',
           'location':{'place_name':'Anatolia','latitude':39,'longitude':32},
           'images':[{'image_url':'/crafts/kilim.jpg'}],
           'material_ids':[material],'technique_ids':[technique],
           'production_process_ids':[process],'status':'published'}
    created=client.post('/api/v1/products',json=craft,headers=alice)
    assert created.status_code==201,created.text
    id=created.json()['id']
    report_data={'subject_type':'product','subject_id':id,'reason':'Misleading claim'}
    assert client.post('/api/v1/moderation/reports',json=report_data,headers=alice).status_code==422
    assert client.post('/api/v1/moderation/reports',json=report_data,headers=bob).status_code==201
    report=client.get('/api/v1/moderation/reports',headers=admin).json()[0]['id']
    assert client.post(f'/api/v1/moderation/reports/{report}/resolve',json={'action':'hide'},headers=admin).status_code==200
    assert client.get(f'/api/v1/products/{id}').status_code==404
    db=open_db()
    assert db.execute('SELECT is_deleted FROM products WHERE id=?',(id,)).fetchone()[0]==1
    assert db.execute('SELECT COUNT(*) FROM products WHERE id=?',(id,)).fetchone()[0]==1
    db.close()


def test_admin_privilege_is_not_claimable_and_draft_cannot_be_reported(client):
    alice=login(client,'alice','alice@example.com')
    bob=login(client,'bob','bob@example.com')
    assert client.get('/api/v1/auth/me',headers=bob).json()['is_admin'] is False
    admin_attempt=client.post('/api/v1/auth/register',json={
        'username':'hacker','email':'hacker@example.com',
        'password':'correct-password-123','is_admin':True
    })
    assert admin_attempt.status_code==201
    new_token=client.post('/api/v1/auth/login',json={
        'email':'hacker@example.com','password':'correct-password-123'
    }).json()['access_token']
    assert client.get('/api/v1/auth/me',headers={'Authorization':'Bearer '+new_token}).json()['is_admin'] is False
    db=open_db()
    material=db.execute("SELECT id FROM choice_options WHERE product_type_id=1 AND kind='material' LIMIT 1").fetchone()[0]
    technique=db.execute("SELECT id FROM choice_options WHERE product_type_id=1 AND kind='technique' LIMIT 1").fetchone()[0]
    process=db.execute("SELECT id FROM choice_options WHERE kind='process' LIMIT 1").fetchone()[0]
    db.close()
    craft={'name':'Private Draft','product_type_id':1,'cultural_story':'Private',
           'location':{'place_name':'Anatolia','latitude':39,'longitude':32},
           'images':[{'image_url':'/crafts/kilim.jpg'}],
           'material_ids':[material],'technique_ids':[technique],
           'production_process_ids':[process],'status':'draft'}
    product_id=client.post('/api/v1/products',json=craft,headers=alice).json()['id']
    report=client.post('/api/v1/moderation/reports',headers=bob,json={
        'subject_type':'product','subject_id':product_id,'reason':'I should not see this draft'
    })
    assert report.status_code==404
