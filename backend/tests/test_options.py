from fastapi.testclient import TestClient
from backend.main import app
import pytest

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv('INDIGENOUSCRAFT_DB_PATH',str(tmp_path/'db.sqlite'))
    with TestClient(app) as c:
        yield c

def authorized(client):
    client.post('/api/v1/auth/register',json={'username':'alice','email':'alice@example.com','password':'correct horse battery staple'})
    r=client.post('/api/v1/auth/login',json={'email':'alice@example.com','password':'correct horse battery staple'})
    return {'Authorization':'Bearer '+r.json()['access_token']}

def test_type_scoped_shared_attribute(client):
    assert client.post('/api/v1/product-types/1/attributes',json={'name':'Pattern'}).status_code==401
    token=authorized(client)
    def add_type(t):
        return client.post(f'/api/v1/product-types/{t}/attributes',json={'name':'Pattern'},headers=token)
    kilim=add_type(1);bowl=add_type(2)
    assert kilim.status_code==201 and bowl.status_code==201
    assert kilim.json()['id']!=bowl.json()['id']
    aid=kilim.json()['id']
    r=client.post(f'/api/v1/product-types/1/attributes/{aid}/options',json={'value':' Diamond '},headers=token)
    assert r.status_code==201,r.text
    assert client.post(f'/api/v1/product-types/1/attributes/{aid}/options',json={'value':'diamond'},headers=token).json()['id']==r.json()['id']
    assert client.post(f'/api/v1/product-types/2/attributes/{aid}/options',json={'value':'wrong'},headers=token).status_code==404
    kilim_options=client.get('/api/v1/product-types/1/options').json()['attributes']
    bowl_options=client.get('/api/v1/product-types/2/options').json()['attributes']
    assert any(option['value']=='Diamond' for attr in kilim_options for option in attr['options'])
    assert all(option['value']!='Diamond' for attr in bowl_options for option in attr['options'])

def test_choices_scoped_and_no_blank(client):
    token=authorized(client)
    r=client.post('/api/v1/product-types/1/choices',json={'kind':'material','name':'  Silk  '},headers=token)
    assert r.status_code==201
    assert r.json()['label']=='Silk'
    assert client.post('/api/v1/product-types/1/choices',json={'kind':'material','name':'silk'},headers=token).json()['id']==r.json()['id']
    assert client.post('/api/v1/product-types/1/choices',json={'kind':'material','name':'  '},headers=token).status_code==422
    assert all(o['label']!='Silk' for o in client.get('/api/v1/product-types/2/options').json()['choices'])


def test_bath_mitt_has_crochet_choices_and_parts(client):
    types = client.get('/api/v1/product-types').json()
    mitt = next(item for item in types if item['name'] == 'Bath Mitt')
    options = client.get(f"/api/v1/product-types/{mitt['id']}/options").json()
    choices = {(item['kind'], item['label']) for item in options['choices']}
    assert {('material', 'Yarn'), ('technique', 'Crochet'), ('process', 'Crocheting')} <= choices
    assert 'Crochet hook' in options['physical_options']['tools']
    assert options['part_attributes']['Cuff'] == ['Cuff style']
    assert {'Body and fingers', 'Cuff', 'Ribbon', 'Flower decoration'} <= set(options['part_suggestions'])


def test_chess_board_construction_is_a_board_attribute(client):
    product_types = client.get('/api/v1/product-types').json()
    chess_id = next(item['id'] for item in product_types if item['name'] == 'Chess Set')
    options = client.get(f'/api/v1/product-types/{chess_id}/options').json()
    attributes = {field['name']: {item['value'] for item in field['options']} for field in options['attributes']}
    assert attributes['Board construction'] == {'Fixed', 'Foldable', 'Unknown / Unverified'}
    assert 'Board construction' in options['part_attributes']['Board']
    assert 'Board construction' not in options['part_attributes']['Pieces']
    assert 'Piece count' in options['part_attributes']['Pieces']
    assert {'31 pieces', '32 pieces'} <= attributes['Piece count']
    assert any(item['kind'] == 'material' and item['label'] == 'Clay' for item in options['choices'])


def test_all_catalog_types_have_questions_and_part_suggestions(client):
    from backend.type_fields import PART_SUGGESTIONS, TYPE_FIELDS, TYPE_NAV

    assert not set(TYPE_NAV) - TYPE_FIELDS.keys()
    assert all(PART_SUGGESTIONS.get(name) for name in TYPE_NAV)
    types = client.get('/api/v1/product-types').json()
    for name, field, part in [
        ('Basket', 'Weave structure', 'Rim'),
        ('Ring', 'Setting', 'Band'),
        ('Drum', 'Membranes', 'Drumhead'),
        ('Lamp', 'Light source', 'Reservoir'),
    ]:
        type_id = next(item['id'] for item in types if item['name'] == name)
        options = client.get(f'/api/v1/product-types/{type_id}/options').json()
        assert field in {attribute['name'] for attribute in options['attributes']}
        assert part in options['part_suggestions']
