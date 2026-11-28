"""Instructor-facing end-to-end API scenario and transaction rollback checks.

These tests use actual FastAPI endpoints plus a temporary SQLite database. They do
not replace full browser acceptance testing, but prove the most important domain flow.
"""
import pytest
from fastapi.testclient import TestClient
from backend.db import open_db
from backend.main import app
import backend.products as products_module


@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setenv('INDIGENOUSCRAFT_DB_PATH',str(tmp_path/'scenario.db'))
    with TestClient(app) as c:
        yield c


def sign_in(client,name):
    email=f'{name}@example.com'
    created=client.post('/api/v1/auth/register',json={
        'username':name,'email':email,'password':'test-password-123'
    })
    assert created.status_code==201,created.text
    result=client.post('/api/v1/auth/login',json={
        'email':email,'password':'test-password-123'
    })
    assert result.status_code==200,result.text
    return {'Authorization':'Bearer '+result.json()['access_token']}


def basic_craft(db,status='draft'):
    options={}
    for kind in ('material','technique','process'):
        row=db.execute("""SELECT id FROM choice_options
          WHERE kind=? AND (product_type_id=1 OR product_type_id IS NULL)
          AND is_active=1 ORDER BY id LIMIT 1""",(kind,)).fetchone()
        options[kind]=row['id']
    return {
        'name':'Anatolian Diamond Kilim',
        'product_type_id':1,
        'cultural_story':'Example of Anatolian weaving traditions.',
        'location':{'place_name':'Anatolia, Türkiye','latitude':39.0,'longitude':33.0},
        'images':[{'image_url':'/crafts/kilim.jpg','caption':'Kilim front'}],
        'material_ids':[options['material']],
        'technique_ids':[options['technique']],
        'production_process_ids':[options['process']],
        'attribute_option_ids':[],
        'status':status,
        'cover_index':0
    }


def test_two_users_shared_attribute_and_full_product_lifecycle(client):
    alice=sign_in(client,'alice')
    bob=sign_in(client,'bob')

    definition=client.post('/api/v1/product-types/1/attributes',headers=alice,
        json={'name':'Pattern'})
    assert definition.status_code==201,definition.text
    attribute_id=definition.json()['id']

    created=client.post(
        f'/api/v1/product-types/1/attributes/{attribute_id}/options',
        headers=alice,json={'value':'Diamond Motif'}
    )
    assert created.status_code==201,created.text
    option_id=created.json()['id']

    # Another real account sees newly added option immediately, but Bowl does not.
    available=client.get('/api/v1/product-types/1/options').json()
    assert any(o['id']==option_id for a in available['attributes'] for o in a['options'])
    bowl=client.get('/api/v1/product-types/2/options').json()
    assert all(o['value']!='Diamond Motif' for a in bowl['attributes'] for o in a['options'])
    assert client.post(f'/api/v1/product-types/2/attributes/{attribute_id}/options',
         headers=bob,json={'value':'Wrong'}).status_code==404

    db=open_db()
    body=basic_craft(db)
    body['attribute_option_ids']=[option_id]
    db.close()

    draft=client.post('/api/v1/products',headers=alice,json=body)
    assert draft.status_code==201,draft.text
    pid=draft.json()['id']
    assert client.get(f'/api/v1/products/{pid}').status_code==404
    assert client.get('/api/v1/products',params={'q':'Diamond Motif'}).json()==[]
    assert client.get(f'/api/v1/users/me/products/{pid}',headers=bob).status_code==404

    # Full owner-only publishing, real database search and cross-user bookmark.
    body['status']='published'
    published=client.put(f'/api/v1/users/me/products/{pid}',headers=alice,json=body)
    assert published.status_code==200,published.text
    assert client.put(f'/api/v1/users/me/products/{pid}',headers=bob,json=body).status_code==404
    matched=client.get('/api/v1/products',params={'q':'Diamond Motif','product_type':'Kilim'}).json()
    assert [p['id'] for p in matched]==[pid]
    assert matched[0]['author']['username']=='alice'
    assert len(matched[0]['images'])==1
    assert matched[0]['attributes']==[{'attribute':'Pattern','value':'Diamond Motif'}]

    assert client.post(f'/api/v1/users/me/bookmarks/{pid}',headers=bob).status_code==201
    assert [x['id'] for x in client.get('/api/v1/users/me/bookmarks',headers=bob).json()]==[pid]
    assert client.get('/api/v1/users/me/bookmarks',headers=alice).json()==[]

    # Soft deletion never cascades through historical bookmark or option relations.
    assert client.delete(f'/api/v1/users/me/products/{pid}',headers=alice).status_code==204
    assert client.get(f'/api/v1/products/{pid}').status_code==404
    assert client.get('/api/v1/products',params={'q':'Diamond Motif'}).json()==[]
    assert client.get('/api/v1/users/me/bookmarks',headers=bob).json()==[]

    persisted=open_db()  # New connection simulates a backend re-opening storage.
    assert persisted.execute('SELECT is_deleted FROM products WHERE id=?',(pid,)).fetchone()[0]==1
    assert persisted.execute('SELECT COUNT(*) FROM bookmarks WHERE product_id=?',(pid,)).fetchone()[0]==1
    assert persisted.execute('SELECT COUNT(*) FROM product_attribute_selections WHERE product_id=? AND option_id=?',
        (pid,option_id)).fetchone()[0]==1
    persisted.close()


def test_create_transaction_rolls_back_all_rows_on_child_failure(client,monkeypatch):
    alice=sign_in(client,'alice')
    db=open_db()
    body=basic_craft(db)
    db.close()

    def broken_children(*_args,**_kwargs):
        raise RuntimeError('Simulated failure while saving product details')

    monkeypatch.setattr(products_module,'replace_children',broken_children)
    with pytest.raises(RuntimeError,match='Simulated failure'):
        client.post('/api/v1/products',json=body,headers=alice)

    db=open_db()
    assert db.execute('SELECT COUNT(*) FROM products').fetchone()[0]==0
    assert db.execute('SELECT COUNT(*) FROM product_images').fetchone()[0]==0
    db.close()
