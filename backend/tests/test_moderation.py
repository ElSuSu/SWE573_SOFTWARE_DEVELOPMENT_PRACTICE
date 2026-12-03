"""Integration tests: report decisions must not break stored craft references."""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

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
    unreported = client.post('/api/v1/products', json={**craft, 'name': 'Unreported craft'}, headers=alice)
    assert unreported.status_code == 201, unreported.text
    unreported_id = unreported.json()['id']
    endpoint = f'/api/v1/moderation/products/{unreported_id}/hide'
    assert client.post(endpoint).status_code == 401
    assert client.post(endpoint, headers=bob).status_code == 403
    assert client.get('/api/v1/moderation/reports', headers=admin).json() == []
    assert client.post(endpoint, headers=admin).status_code == 204
    assert client.get(f'/api/v1/products/{unreported_id}').status_code == 404
    assert client.post(endpoint, headers=admin).status_code == 404
    with open_db() as db:
        assert db.execute('SELECT is_deleted FROM products WHERE id=?', (unreported_id,)).fetchone()[0] == 1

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


def test_craft_comments_and_stories_are_independently_moderated(client):
    alice = login(client, 'alice', 'alice@example.com')
    bob = login(client, 'bob', 'bob@example.com')
    admin = login(client, 'admin', 'admin@example.com')
    db = open_db()
    db.execute("UPDATE users SET is_admin=1 WHERE username='admin'")
    material = db.execute("SELECT id FROM choice_options WHERE product_type_id=1 AND kind='material' LIMIT 1").fetchone()[0]
    technique = db.execute("SELECT id FROM choice_options WHERE product_type_id=1 AND kind='technique' LIMIT 1").fetchone()[0]
    process = db.execute("SELECT id FROM choice_options WHERE kind='process' LIMIT 1").fetchone()[0]
    db.commit()
    db.close()
    craft = {
        'name': 'Family kilim', 'product_type_id': 1, 'cultural_story': 'Kept in our family home.',
        'location': {'place_name': 'Anatolia', 'latitude': 39, 'longitude': 32},
        'images': [{'image_url': '/crafts/kilim.jpg'}],
        'material_ids': [material], 'technique_ids': [technique],
        'production_process_ids': [process], 'status': 'published',
    }
    created = client.post('/api/v1/products', json=craft, headers=alice)
    assert created.status_code == 201, created.text
    product_url = f"/api/v1/products/{created.json()['id']}"
    url = product_url + '/contributions'
    comment = {'kind': 'comment', 'body': '  I recognize this pattern.  '}
    story = {'kind': 'story', 'body': 'My aunt kept hers by the front door.'}
    assert client.post(url, json=comment).status_code == 401
    assert client.post(url, json={'kind': 'comment', 'body': 'x' * 1001}, headers=bob).status_code == 422
    posted_comment = client.post(url, json=comment, headers=bob)
    assert posted_comment.status_code == 201, posted_comment.text
    posted_story = client.post(url, json=story, headers=bob)
    assert posted_story.status_code == 201, posted_story.text
    entries = client.get(url).json()['items']
    assert [entry['kind'] for entry in entries] == ['story', 'comment']
    assert entries[1]['body'] == comment['body'].strip()
    assert entries[0]['username'] == 'bob'
    assert 'email' not in entries[0]
    story_url = f"{url}/{posted_story.json()['id']}"
    story['body'] += ' She picked the colors herself.'
    assert client.put(story_url, json=story, headers=alice).status_code == 404
    assert client.put(story_url, json=story, headers=bob).status_code == 200
    assert client.get(url).json()['items'][0]['body'] == story['body']
    assert client.delete(story_url, headers=alice).status_code == 404
    assert client.delete(story_url, headers=bob).status_code == 200

    report_data = {'subject_type': 'contribution', 'subject_id': posted_comment.json()['id'],
                   'reason': 'Please review this comment.'}
    reports = '/api/v1/moderation/reports'
    assert client.post(reports, json=report_data, headers=bob).status_code == 422
    report = client.post(reports, json=report_data, headers=alice)
    assert report.status_code == 201, report.text
    decision = client.post(f"{reports}/{report.json()['id']}/resolve", json={'action': 'hide'}, headers=admin)
    assert decision.status_code == 200, decision.text
    assert client.get(url).json()['items'] == []
    assert client.get(product_url).json()['cultural_story'] == craft['cultural_story']

    craft['status'] = 'draft'
    draft = client.post('/api/v1/products', json=craft, headers=alice)
    assert draft.status_code == 201, draft.text
    draft_url = f"/api/v1/products/{draft.json()['id']}/contributions"
    assert client.get(draft_url).status_code == 404
    assert client.post(draft_url, json=comment, headers=bob).status_code == 404


def verify_report_limit_and_concurrent_decisions(client):
    reporter = login(client, 'reporter_limit', 'reporter_limit@example.com')
    other = login(client, 'other_reporter', 'other_reporter@example.com')
    arbiter = login(client, 'arbiter_one', 'arbiter_one@example.com')
    reviewer = login(client, 'arbiter_two', 'arbiter_two@example.com')
    db = open_db()
    try:
        db.execute("UPDATE users SET is_admin=1 WHERE username IN ('arbiter_one','arbiter_two')")
        options = [
            db.execute("""
                INSERT INTO choice_options(product_type_id,kind,label)
                VALUES(1,'material',?) RETURNING id
            """, (f'Rate-limit fixture {index}',)).fetchone()['id']
            for index in range(12)
        ]
        db.commit()
    finally:
        db.close()

    url = '/api/v1/moderation/reports'

    def report(option_id, headers):
        return client.post(url, headers=headers, json={
            'subject_type': 'choice_option', 'subject_id': option_id, 'reason': 'Review this material.',
        })

    initial = [report(option_id, reporter) for option_id in options[:9]]
    assert [result.status_code for result in initial] == [201] * 9
    start = Barrier(2)

    def submit(option_id):
        start.wait(timeout=5)
        return report(option_id, reporter)

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(submit, options[9:11]))
    assert sorted(response.status_code for response in outcomes) == [201, 429]
    blocked = next(response for response in outcomes if response.status_code == 429)
    assert 1 <= int(blocked.headers['Retry-After']) <= 3600
    assert report(options[0], reporter).status_code == 409
    assert report(options[11], other).status_code == 201

    report_id = initial[0].json()['id']
    start = Barrier(2)

    def decide(decision):
        action, headers = decision
        start.wait(timeout=5)
        return client.post(f'{url}/{report_id}/resolve', headers=headers, json={'action': action})

    with ThreadPoolExecutor(max_workers=2) as pool:
        decisions = list(pool.map(decide, [('hide', arbiter), ('dismiss', reviewer)]))
    assert sorted(response.status_code for response in decisions) == [200, 409]
    winner = next(response.json()['status'] for response in decisions if response.status_code == 200)

    db = open_db()
    try:
        stored = db.execute('SELECT status FROM moderation_reports WHERE id=?', (report_id,)).fetchone()
        assert stored['status'] == winner
        option = db.execute('SELECT is_active FROM choice_options WHERE id=?', (options[0],)).fetchone()
        assert option['is_active'] == (0 if winner == 'actioned' else 1)
        db.execute('UPDATE moderation_reports SET created_at=? WHERE id=?', ('2000-01-01 00:00:00', report_id))
        db.commit()
    finally:
        db.close()
    assert report(options[11], reporter).status_code == 201


def test_sqlite_report_limit_and_concurrent_decisions(client):
    verify_report_limit_and_concurrent_decisions(client)
