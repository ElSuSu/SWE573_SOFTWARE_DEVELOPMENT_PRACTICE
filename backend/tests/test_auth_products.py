import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.db import open_db

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setenv('INDIGENOUSCRAFT_DB_PATH',str(tmp_path/'app.db'))
    with TestClient(app) as c:
        yield c

def auth(c,username='alice',email='alice@example.com'):
    assert c.post('/api/v1/auth/register',json={'username':username,'email':email,'password':'test-password-123'}).status_code==201
    r=c.post('/api/v1/auth/login',json={'email':email,'password':'test-password-123'})
    assert r.status_code==200,r.text
    return {'Authorization':'Bearer '+r.json()['access_token']}

def craft(c,status='draft',kind=1):
    options=c.get('/api/v1/product-types').json()
    assert {item["name"] for item in options} >= {"Kilim", "Bowl", "Bag", "Necklace", "Chess Set"}
    db=open_db()
    ids={k:db.execute('SELECT id FROM choice_options WHERE kind=? AND (product_type_id=? OR product_type_id IS NULL) ORDER BY id LIMIT 1',(k,kind)).fetchone()['id'] for k in ('material','technique','process')}
    db.close()
    return dict(name='Example',product_type_id=kind,cultural_story='Cultural heritage text',
                location={'place_name':'Anatolia','latitude':40,'longitude':29},
                images=[{'image_url':'/crafts/kilim.jpg'}],material_ids=[ids['material']],
                technique_ids=[ids['technique']],production_process_ids=[ids['process']],
                status=status,cover_index=0)

def test_registration_login_logout_and_privacy(client):
    assert client.get('/api/v1/auth/me').status_code==401
    token=auth(client)
    assert client.get('/api/v1/auth/me',headers=token).status_code==200
    assert client.post('/api/v1/auth/register',json={'username':'alice','email':'alice@example.com','password':'test-password-123'}).status_code==409
    assert client.post('/api/v1/auth/login',json={'email':'alice@example.com','password':'bad'}).status_code==401
    assert client.post('/api/v1/auth/logout',headers=token).status_code==204
    assert client.get('/api/v1/auth/me',headers=token).status_code==401

def test_draft_publish_edit_soft_delete(client):
    alice=auth(client)
    data=craft(client)
    assert client.post('/api/v1/products',json=data).status_code==401
    r=client.post('/api/v1/products',json=data,headers=alice)
    assert r.status_code==201,r.text
    pid=r.json()['id']
    assert client.get('/api/v1/products').json()==[]
    assert client.get(f'/api/v1/products/{pid}').status_code==404
    assert client.get('/api/v1/users/me/products',headers=alice).json()[0]['id']==pid
    bob=auth(client,'bob','bob@example.com')
    assert client.get(f'/api/v1/users/me/products/{pid}',headers=bob).status_code==404
    assert client.put(f'/api/v1/users/me/products/{pid}',json={**data,'status':'published'},headers=bob).status_code==404
    data['status']='published'
    assert client.put(f'/api/v1/users/me/products/{pid}',json=data,headers=alice).status_code==200
    assert client.get(f'/api/v1/products/{pid}').status_code==200
    assert client.put(f'/api/v1/users/me/products/{pid}',json={**data,'status':'draft'},headers=alice).status_code==422
    assert client.delete(f'/api/v1/users/me/products/{pid}',headers=bob).status_code==404
    assert client.delete(f'/api/v1/users/me/products/{pid}',headers=alice).status_code==204
    assert client.get(f'/api/v1/products/{pid}').status_code==404
    assert client.get('/api/v1/users/me/products',headers=alice).json()==[]

def test_required_fields_and_product_type_scoping(client):
    alice=auth(client)
    data=craft(client,status='published')
    assert client.post('/api/v1/products',json={**data,'images':[]},headers=alice).status_code==422
    assert client.post('/api/v1/products',json={**data,'material_ids':[]},headers=alice).status_code==422
    assert client.post('/api/v1/products',json={**data,'cover_index':2},headers=alice).status_code==422
    assert client.post('/api/v1/products',json={**data,'product_type_id':2},headers=alice).status_code==422
    assert client.post('/api/v1/products',json={**data,'status':'published'},headers=alice).status_code==201

def test_bookmarks_private_and_published_only(client):
    alice=auth(client)
    published=client.post('/api/v1/products',json=craft(client,status='published'),headers=alice).json()['id']
    draft=client.post('/api/v1/products',json=craft(client,status='draft'),headers=alice).json()['id']
    bob=auth(client,'bob','bob@example.com')
    assert client.post(f'/api/v1/users/me/bookmarks/{published}').status_code==401
    assert client.post(f'/api/v1/users/me/bookmarks/{draft}',headers=bob).status_code==404
    assert client.post(f'/api/v1/users/me/bookmarks/{published}',headers=bob).status_code==201
    assert len(client.get('/api/v1/users/me/bookmarks',headers=bob).json())==1
    assert client.get('/api/v1/users/me/bookmarks',headers=alice).json()==[]
    assert client.delete(f'/api/v1/users/me/bookmarks/{published}',headers=bob).status_code==204
    assert client.get('/api/v1/users/me/bookmarks',headers=bob).json()==[]


def test_advanced_search_and_related(client):
    alice=auth(client)
    first=craft(client,status='published')
    first['name']='Beautiful Kilim'
    first['location']['place_name']='Anatolia'
    other=craft(client,status='published',kind=2)
    other['name']='Ceramic Bowl'
    other['location']['place_name']='Iznik'
    k=client.post('/api/v1/products',json=first,headers=alice).json()['id']
    b=client.post('/api/v1/products',json=other,headers=alice).json()['id']
    assert [x['id'] for x in client.get('/api/v1/products',params={'product_type':'Kilim','location':'Anatolia'}).json()]==[k]
    assert client.get('/api/v1/products',params={'product_type':'Kilim','location':'Iznik'}).json()==[]
    assert [x['id'] for x in client.get('/api/v1/products',params={'q':'Clay'}).json()]==[b]
    assert [x['id'] for x in client.get('/api/v1/products',params={'material':'Wool'}).json()]==[k]
    assert len(client.get(f'/api/v1/products/{k}').json()['materials'])==1
    assert client.get(f'/api/v1/products/{k}/related').json()==[]
    assert client.get('/api/v1/products',params={'sort':'what'}).status_code==422


def test_public_profile_hides_drafts_and_email(client):
    alice=auth(client)
    published=client.post('/api/v1/products',json=craft(client,status='published'),headers=alice).json()['id']
    client.post('/api/v1/products',json=craft(client,status='draft'),headers=alice)
    own=client.get('/api/v1/users/me',headers=alice)
    assert own.status_code==200
    assert own.json()['email']=='alice@example.com'
    uid=own.json()['id']
    profile=client.get(f'/api/v1/users/{uid}').json()
    assert profile['username']=='alice'
    assert 'email' not in profile
    assert [p['id'] for p in profile['products']]==[published]
    updated=client.patch('/api/v1/users/me',json={'bio':'Researcher'},headers=alice)
    assert updated.json()['bio']=='Researcher'
    assert client.get(f'/api/v1/users/{uid}').json()['bio']=='Researcher'
    assert client.patch('/api/v1/users/me',json={'avatar_url':'javascript:alert(1)'},headers=alice).status_code==422


def test_public_product_author_has_no_email(client):
    alice=auth(client)
    pid=client.post('/api/v1/products',json=craft(client,status='published'),headers=alice).json()['id']
    product=client.get(f'/api/v1/products/{pid}').json()
    assert product['author']['username']=='alice'
    assert 'email' not in product['author']


def test_seeded_explore_is_stable_and_no_duplicates_across_pages(client):
    alice=auth(client)
    for i in range(28):
        data=craft(client,status='published')
        data['name']='Demo '+str(i)
        assert client.post('/api/v1/products',json=data,headers=alice).status_code==201
    params={'sort':'explore','seed':54321,'limit':20}
    first=client.get('/api/v1/products',params=params).json()
    second=client.get('/api/v1/products',params={**params,'offset':20}).json()
    again=client.get('/api/v1/products',params=params).json()
    assert [p['id'] for p in first]==[p['id'] for p in again]
    assert len(first)==20 and len(second)==8
    assert len({p['id'] for p in first+second})==28


def test_type_specific_process_can_be_used_after_add_new(client):
    alice=auth(client)
    response=client.post('/api/v1/product-types/1/choices',json={'kind':'process','name':'Natural Dyeing'},headers=alice)
    assert response.status_code==201,response.text
    new_id=response.json()['id']
    data=craft(client,status='published')
    data['production_process_ids']=[new_id]
    result=client.post('/api/v1/products',json=data,headers=alice)
    assert result.status_code==201,result.text
    saved=client.get(f"/api/v1/products/{result.json()['id']}").json()
    assert saved['production_process']==['Natural Dyeing']
    other=craft(client,status='published',kind=2)
    other['production_process_ids']=[new_id]
    denied=client.post('/api/v1/products',json=other,headers=alice)
    assert denied.status_code==422,denied.text

def test_soft_delete_preserves_bookmark_record_but_hides_it(client):
    alice=auth(client)
    public_id=client.post('/api/v1/products',json=craft(client,status='published'),headers=alice).json()['id']
    bob=auth(client,'bob','bob@example.com')
    assert client.post(f'/api/v1/users/me/bookmarks/{public_id}',headers=bob).status_code==201
    assert len(client.get('/api/v1/users/me/bookmarks',headers=bob).json())==1
    assert client.delete(f'/api/v1/users/me/products/{public_id}',headers=alice).status_code==204
    assert client.get('/api/v1/users/me/bookmarks',headers=bob).json()==[]
    db=open_db()
    assert db.execute('SELECT COUNT(*) FROM bookmarks WHERE product_id=?',(public_id,)).fetchone()[0]==1
    assert db.execute('SELECT is_deleted FROM products WHERE id=?',(public_id,)).fetchone()[0]==1
    db.close()

def test_updating_product_replaces_children_and_preserves_authorization(client):
    alice=auth(client)
    body=craft(client,status='draft')
    product_id=client.post('/api/v1/products',json=body,headers=alice).json()['id']
    before=client.get(f'/api/v1/users/me/products/{product_id}',headers=alice).json()
    assert len(before['images'])==1
    body['images']=[{'image_url':'/crafts/kilim.jpg'},{'image_url':'/crafts/bowl.jpg'}]
    body['cover_index']=1
    assert client.put(f'/api/v1/users/me/products/{product_id}',json=body,headers=alice).status_code==200
    after=client.get(f'/api/v1/users/me/products/{product_id}',headers=alice).json()
    assert len(after['images'])==2
    assert sum(int(i['is_cover']) for i in after['images'])==1
    db=open_db()
    assert db.execute('SELECT COUNT(*) FROM product_images WHERE product_id=?',(product_id,)).fetchone()[0]==2
    db.close()


def test_chess_set_keeps_part_selections_and_photo_location(client):
    headers = auth(client)
    chess = next(item for item in client.get('/api/v1/product-types').json() if item['name'] == 'Chess Set')
    options = client.get(f"/api/v1/product-types/{chess['id']}/options").json()
    assert options['part_suggestions'][:2] == ['Board', 'Pieces']
    choices = {(item['kind'], item['label']): item['id'] for item in options['choices']}
    attributes = {item['name']: item['options'][0]['id'] for item in options['attributes']}
    payload = {
        **craft(client, status='published'),
        'product_type_id': chess['id'],
        'location': {'place_name': 'Unknown / Unverified', 'latitude': None, 'longitude': None},
        'photographed_at': 'Khazrati Imam Complex, Tashkent, Uzbekistan',
        'material_ids': [], 'technique_ids': [], 'production_process_ids': [],
        'parts': [
            {'name': 'Board', 'material_ids': [choices['material', 'Wood']],
             'production_process_ids': [choices['process', 'Finishing']],
             'attribute_option_ids': [attributes['Board Pattern']]},
            {'name': 'Pieces', 'technique_ids': [choices['technique', 'Painting']],
             'attribute_option_ids': [attributes['Piece Style']]},
        ],
    }
    added = client.post('/api/v1/products', headers=headers, json=payload)
    assert added.status_code == 201, added.text
    product_id = added.json()['id']
    product = client.get(f'/api/v1/products/{product_id}').json()
    assert product['parts'][0]['materials'] == ['Wood']
    assert product['parts'][1]['techniques'] == ['Painting']
    assert product['photographed_at'] == payload['photographed_at']
    assert client.get('/api/v1/products', params={'material': 'Wood'}).json() == [product]
    assert client.get('/api/v1/products', params={'location': 'Tashkent'}).json() == []
    assert client.get('/api/v1/products', params={'q': 'Tashkent'}).json() == [product]
    payload['parts'].reverse()
    updated = client.put(f'/api/v1/users/me/products/{product_id}', headers=headers, json=payload)
    assert updated.status_code == 200, updated.text
    assert [part['name'] for part in client.get(f'/api/v1/products/{product_id}').json()['parts']] == ['Pieces', 'Board']

def test_partial_draft_reopens_and_requires_completion_to_publish(client):
    headers = auth(client)
    draft = {'status': 'draft', 'product_type_id': 1, 'parts': [{'name': 'Border'}]}
    created = client.post('/api/v1/products', json=draft, headers=headers)
    assert created.status_code == 201, created.text
    path = '/api/v1/users/me/products/' + str(created.json()['id'])
    saved = client.get(path, headers=headers).json()
    assert saved['parts'][0]['name'] == 'Border'
    assert saved['location']['latitude'] is None
    assert saved['images'] == []
    assert client.put(path, json={**draft, 'status': 'published'}, headers=headers).status_code == 422
    assert client.get('/api/v1/products').json() == []
    assert client.put(path, json={**draft, 'name': 'Work in progress'}, headers=headers).status_code == 200
    assert client.get(path, headers=headers).json()['name'] == 'Work in progress'
    assert client.put(path, json=craft(client, status='published'), headers=headers).status_code == 200


def test_description_saved_on_craft_and_part(client):
    headers = auth(client)
    data = craft(client)
    data['description'] = {'colors': ['Blue', 'White'], 'form': '3D', 'textures': ['Woven']}
    data['parts'] = [{'name': 'Border', 'description': {
        'measurements': {'width': 20, 'unit': 'mm'},
        'custom_measurements': [{'name': 'Wall angle', 'value': 22.5, 'unit': '°'}],
        'process_observation': 'The artisan tapped a tool against the wood.',
        'tools': ['Chisel', 'Mallet'],
    }}]
    result = client.post('/api/v1/products', headers=headers, json=data)
    assert result.status_code == 201, result.text
    product_id = result.json()['id']
    owner_path = f'/api/v1/users/me/products/{product_id}'
    draft = client.get(owner_path, headers=headers).json()
    assert draft['description']['colors'] == ['Blue', 'White']
    assert draft['parts'][0]['description']['measurements'] == {'width': 20, 'unit': 'mm'}
    assert draft['parts'][0]['description']['custom_measurements'] == [
        {'name': 'Wall angle', 'value': 22.5, 'unit': '°'}
    ]
    data['status'] = 'published'
    assert client.put(owner_path, headers=headers, json=data).status_code == 200
    public = client.get(f'/api/v1/products/{product_id}').json()
    assert public['description']['form'] == '3D'
    assert public['description']['textures'] == ['Woven']
    assert public['parts'][0]['description']['tools'] == ['Chisel', 'Mallet']
    assert public['parts'][0]['description']['custom_measurements'] == draft['parts'][0]['description']['custom_measurements']
    assert public['parts'][0]['description']['process_observation'] == data['parts'][0]['description']['process_observation']


def test_part_mode_publishes_without_a_duplicate_whole_description(client):
    headers = auth(client)
    data = craft(client)
    data.update(description_mode='parts', cultural_story='', photographed_at='Istanbul',
                photo_latitude=41.01, photo_longitude=28.98)
    part = {key: data.pop(key) for key in ('material_ids', 'technique_ids', 'production_process_ids')}
    created = client.post('/api/v1/products', headers=headers, json=data)
    assert created.status_code == 201, created.text
    product_id = created.json()['id']
    path = f'/api/v1/users/me/products/{product_id}'
    assert client.get(path, headers=headers).json()['description_mode'] == 'parts'
    data['status'] = 'published'
    assert client.put(path, headers=headers, json=data).status_code == 422
    data['parts'] = [dict(part, name='Body'), {'name': 'Border', 'description': {'colors': ['Blue']}}]
    assert client.put(path, headers=headers, json=data).status_code == 200
    public = client.get(f'/api/v1/products/{product_id}').json()
    assert public['description_mode'] == 'parts'
    assert (public['photo_latitude'], public['photo_longitude']) == (41.01, 28.98)
    assert public['cultural_story'] == ''
    assert [part['name'] for part in public['parts']] == ['Body', 'Border']


def test_editor_requires_photographed_location_to_publish_but_not_to_save_draft(client):
    headers = auth(client)
    data = {**craft(client), 'description_mode': 'whole'}
    assert client.post('/api/v1/products', headers=headers, json=data).status_code == 201
    data['status'] = 'published'
    rejected = client.post('/api/v1/products', headers=headers, json=data)
    assert rejected.status_code == 422
    assert 'photographed location' in rejected.text
    data['photographed_at'] = 'Istanbul'
    assert client.post('/api/v1/products', headers=headers, json=data).status_code == 201


def test_tags_round_trip_and_filter_only_published_crafts(client):
    headers = auth(client)
    data = craft(client)
    data['description'] = {'tags': [' Family   Keepsake ', 'family keepsake', 'Çini']}
    created = client.post('/api/v1/products', headers=headers, json=data)
    assert created.status_code == 201, created.text
    product_id = created.json()['id']
    path = f'/api/v1/users/me/products/{product_id}'
    assert client.get(path, headers=headers).json()['description']['tags'] == ['family keepsake', 'çini']
    assert client.get('/api/v1/products', params={'tag': 'çini'}).json() == []

    data['status'] = 'published'
    assert client.put(path, headers=headers, json=data).status_code == 200
    assert client.get(f'/api/v1/products/{product_id}').json()['description']['tags'] == ['family keepsake', 'çini']
    results = client.get('/api/v1/products', params={'tag': ' ÇİNİ ', 'location': data['location']['place_name']}).json()
    assert [entry['id'] for entry in results] == [product_id]
    assert client.get('/api/v1/products', params={'tag': 'çini', 'material': 'nonexistent material'}).json() == []

    data['description']['tags'] = ['family keepsake']
    assert client.put(path, headers=headers, json=data).status_code == 200
    assert client.get('/api/v1/products', params={'tag': 'çini'}).json() == []


def test_catalog_matches_custom_part_material_and_separate_locations(client):
    headers = auth(client)
    material = client.post('/api/v1/product-types/1/choices', headers=headers,
                           json={'kind': 'material', 'name': 'Horse Hair'})
    assert material.status_code == 201, material.text
    body = craft(client, status='published')
    body.update(photographed_at='Taşkent, Uzbekistan', photo_latitude=41.3, photo_longitude=69.2,
                production_year=1923, production_year_end=1933)
    body['parts'] = [{'name': 'Ring pull tassel', 'material_ids': [material.json()['id']]}]
    created = client.post('/api/v1/products', headers=headers, json=body)
    assert created.status_code == 201, created.text
    product_id = created.json()['id']

    unpinned = craft(client, status='published')
    unpinned['photographed_at'] = 'Uzbekistan'
    added = client.post('/api/v1/products', headers=headers, json=unpinned)
    assert added.status_code == 201, added.text
    unpinned_id = added.json()['id']

    unknown = client.post('/api/v1/products', headers=headers, json={
        **unpinned, 'photographed_at': 'Unknown / Unverified',
    })
    assert unknown.status_code == 201, unknown.text

    def matches(**params):
        result = client.get('/api/v1/products', params=params)
        assert result.status_code == 200, result.text
        return {item['id'] for item in result.json()}

    assert matches(material='horse hair') == {product_id}
    assert matches(photographed_at='taskent', location='Anatolia', material='Horse Hair') == {product_id}
    assert matches(location='Uzbekistan') == set()
    assert matches(photo_pin='with_pin') == {product_id}
    assert matches(photographed_at='Uzbekistan', photo_pin='without_pin') == {unpinned_id}
    assert matches(photo_pin='without_pin') == {unpinned_id}
    assert unpinned_id in matches()
    assert matches(year_from=1933, year_to=1940) == {product_id}
    assert matches(year_from=1934) == set()
    assert matches(year_to=1922) == set()
    assert client.get('/api/v1/products', params={'year_from': 2000, 'year_to': 1900}).status_code == 422


def test_story_context_is_optional_and_survives_publication(client):
    headers = auth(client)
    data = craft(client)
    created = client.post('/api/v1/products', headers=headers, json=data)
    assert created.status_code == 201, created.text
    product_id = created.json()['id']
    owner_path = f'/api/v1/users/me/products/{product_id}'
    assert client.get(owner_path, headers=headers).json()['cultural_story'] == data['cultural_story']

    data['description'] = {'story_relationship': 'family', 'story_basis': 'fictional', 'tags': ['heirloom']}
    assert client.put(owner_path, headers=headers, json=data).status_code == 200
    assert client.get(owner_path, headers=headers).json()['description'] == data['description']
    data['status'] = 'published'
    assert client.put(owner_path, headers=headers, json=data).status_code == 200
    public = client.get(f'/api/v1/products/{product_id}').json()
    assert public['cultural_story'] == data['cultural_story']
    assert public['description'] == data['description']


def test_ordered_production_steps_survive_draft_and_publish(client):
    owner = auth(client)
    visitor = auth(client, 'step_visitor', 'steps@example.com')
    data = craft(client, status='draft')
    steps = [
        {'title': 'Prepare the wool', 'explanation': 'Sort and twist the fibres.'},
        {'title': 'Weave the field', 'explanation': ''},
    ]
    data['description'] = {'production_steps': steps}
    created = client.post('/api/v1/products', json=data, headers=owner)
    assert created.status_code == 201, created.text
    product_id = created.json()['id']
    path = f'/api/v1/users/me/products/{product_id}'
    public = f'/api/v1/products/{product_id}'
    assert client.get(path, headers=owner).json()['description']['production_steps'] == steps
    assert client.get(public).status_code == 404
    data['status'] = 'published'
    assert client.put(path, json=data, headers=owner).status_code == 422

    steps[1]['explanation'] = 'Weave the dyed weft across the warp.'
    data['description']['production_steps'] = steps[::-1]
    assert client.put(path, json=data, headers=visitor).status_code == 404
    published = client.put(path, json=data, headers=owner)
    assert published.status_code == 200, published.text
    detail = client.get(public).json()
    assert detail['description']['production_steps'] == steps[::-1]
    assert detail['production_process']
    data['description']['production_steps'] = []
    assert client.put(path, json=data, headers=owner).status_code == 200
    assert not client.get(public).json()['description'].get('production_steps')


def test_other_category_custom_name_round_trip(client):
    owner = auth(client)
    types = client.get('/api/v1/product-types').json()
    other = next(item['id'] for item in types if item['name'] == 'Other Craft')
    draft = {'product_type_id': other, 'status': 'draft',
             'description': {'custom_category': '  Paper folding  '}}
    saved = client.post('/api/v1/products', json=draft, headers=owner)
    assert saved.status_code == 201, saved.text
    path = f"/api/v1/users/me/products/{saved.json()['id']}"
    assert client.get(path, headers=owner).json()['description']['custom_category'] == 'Paper folding'
    assert client.put(path, json={**draft, 'product_type_id': 1}, headers=owner).status_code == 422
    assert client.put(path, json={**draft, 'description': {'custom_category': ' '}}, headers=owner).status_code == 200
    assert not client.get(path, headers=owner).json()['description'].get('custom_category')


def test_add_product_type_within_category(client):
    owner = auth(client)
    payload = {'name': '  Handmade soap  ', 'category': 'Personal care'}
    assert client.post('/api/v1/product-types', json=payload).status_code == 401
    result = client.post('/api/v1/product-types', json=payload, headers=owner)
    assert result.status_code == 201, result.text
    entry = result.json()
    assert entry['name'] == 'Handmade soap'
    assert entry['category'] == 'Personal care'
    assert entry in client.get('/api/v1/product-types').json()
    assert client.post('/api/v1/product-types', json={**payload, 'name': 'HANDMADE SOAP'}, headers=owner).json() == entry
    assert client.post('/api/v1/product-types', json={**payload, 'category': 'Other'}, headers=owner).status_code == 409
    record = craft(client, status='published', kind=entry['id'])
    published = client.post('/api/v1/products', json=record, headers=owner)
    assert published.status_code == 201, published.text
    assert [item['id'] for item in client.get('/api/v1/products', params={'category': 'Personal care'}).json()] == [published.json()['id']]


def test_other_descriptions_round_trip_on_craft_and_part(client):
    owner = auth(client)
    data = craft(client, status='published')
    data['description'] = {'textures': ['Other / Unverified'],
                           'other_details': {'Surface texture': '  Hammered finish  '}}
    data['parts'] = [{'name': 'Handle', 'description': {
        'tools': ['Other / Unverified'], 'other_details': {'Tools': 'Burnisher', 'Colors': ' '}}}]
    saved = client.post('/api/v1/products', json=data, headers=owner)
    assert saved.status_code == 201, saved.text
    product_id = saved.json()['id']
    for response in (client.get(f'/api/v1/products/{product_id}'),
                     client.get(f'/api/v1/users/me/products/{product_id}', headers=owner)):
        result = response.json()
        assert result['description']['other_details'] == {'Surface texture': 'Hammered finish'}
        assert result['parts'][0]['description']['other_details'] == {'Tools': 'Burnisher'}


def test_related_lookup_can_detect_more_than_six_public_crafts(client):
    owner = auth(client)
    published = craft(client, status='published')
    first = client.post('/api/v1/products', json=published, headers=owner)
    assert first.status_code == 201, first.text
    product_id = first.json()['id']

    for index in range(7):
        response = client.post('/api/v1/products', json={**published, 'name': f'Related {index}'}, headers=owner)
        assert response.status_code == 201, response.text
    draft = client.post('/api/v1/products', json={**published, 'status': 'draft'}, headers=owner)
    assert draft.status_code == 201, draft.text
    other_type = client.post('/api/v1/products', json=craft(client, status='published', kind=2), headers=owner)
    assert other_type.status_code == 201, other_type.text

    url = f'/api/v1/products/{product_id}/related'
    first_six = client.get(url).json()
    preview = client.get(url, params={'limit': 7}).json()
    assert len(first_six) == 6
    assert len(preview) == 7
    assert preview[:6] == first_six
    assert all(item['product_type'] == 'Kilim' for item in preview)
    assert {product_id, draft.json()['id'], other_type.json()['id']}.isdisjoint(
        item['id'] for item in preview
    )
