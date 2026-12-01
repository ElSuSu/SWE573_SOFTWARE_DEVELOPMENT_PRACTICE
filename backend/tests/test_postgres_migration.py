import os
from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backend.db import DATABASE_URL_ENV
from backend.main import app
from backend.migrate_sqlite import migrate
from backend.tests.test_auth_products import auth, craft
from backend.tests.test_moderation import verify_report_limit_and_concurrent_decisions


def test_postgres_import_and_restart(tmp_path, monkeypatch):
    url = os.environ.get('INDIGENOUSCRAFT_TEST_POSTGRES_URL')
    if not url:
        pytest.skip('Requires a disposable, empty PostgreSQL database')
    source = tmp_path / 'source.db'
    media = tmp_path / 'uploads'
    monkeypatch.setenv('INDIGENOUSCRAFT_DB_PATH', str(source))
    monkeypatch.setenv('INDIGENOUSCRAFT_MEDIA_DIR', str(media))
    buffer = BytesIO()
    Image.new('RGB', (3, 3)).save(buffer, format='PNG')
    image = buffer.getvalue()

    with TestClient(app) as client:
        headers = auth(client)
        upload = client.post('/api/v1/images', headers=headers,
                             files={'file': ('craft.png', image, 'image/png')})
        assert upload.status_code == 201
        image_url = upload.json()['image_url']
        data = craft(client, status='published')
        data['images'] = [{'image_url': image_url}]
        data['description'] = {'tags': [' Family Keepsake ', 'family keepsake']}
        data['photographed_at'] = 'Tashkent'
        data['parts'] = [
            {'name': 'Main textile', 'material_ids': data['material_ids']},
            {'name': 'Fringe', 'technique_ids': data['technique_ids']},
        ]
        product = client.post('/api/v1/products', headers=headers, json=data)
        assert product.status_code == 201
        product_id = product.json()['id']
        assert client.post(f'/api/v1/users/me/bookmarks/{product_id}', headers=headers).status_code == 201
        original = client.get(f'/api/v1/products/{product_id}').json()

    with pytest.raises(ValueError, match='referenced uploads'):
        migrate(source, tmp_path / 'missing', url)
    counts = migrate(source, media, url)
    assert counts['products'] == counts['bookmarks'] == counts['uploaded_images'] == 1
    with pytest.raises(ValueError, match='target must be empty'):
        migrate(source, media, url)

    monkeypatch.setenv(DATABASE_URL_ENV, url)
    with TestClient(app) as client:
        assert client.get('/api/v1/auth/me', headers=headers).status_code == 200
        assert client.get(f'/api/v1/products/{product_id}').json() == original
        assert client.get('/api/v1/products', params={'material': 'wOOL', 'sort': 'explore'}).json() == [original]
        assert client.get('/api/v1/products', params={'tag': ' FAMILY  KEEPSAKE ', 'material': 'wool'}).json() == [original]
        assert client.get('/api/v1/products', params={'tag': 'keepsake'}).json() == []
        assert client.get(image_url).content == image
        owner_product = client.get(f'/api/v1/users/me/products/{product_id}', headers=headers).json()
        assert owner_product['parts'][0]['material_ids'] == data['material_ids']
        assert original['parts'][0]['materials'] == ['Wool']
        assert client.get('/api/v1/products', params={'q': 'Fringe'}).json() == [original]
        assert client.get('/api/v1/products', params={'q': 'Tashkent'}).json() == [original]
        assert client.get('/api/v1/products', params={'photographed_at': 'tashkent', 'photo_pin': 'without_pin'}).json() == [original]
        assert client.get('/api/v1/products', params={'photo_pin': 'with_pin'}).json() == []
        assert client.put(f'/api/v1/users/me/products/{product_id}', headers=headers,
                          json={**data, 'parts': [{'name': 'Fringe', 'material_ids': [999999]}]}).status_code == 422
        assert len(client.get('/api/v1/users/me/bookmarks', headers=headers).json()) == 1
        upload = client.post('/api/v1/images', headers=headers,
                             files={'file': ('new.png', image, 'image/png')})
        assert upload.status_code == 201
        new_url = upload.json()['image_url']
        other_headers = auth(client, 'bob', 'bob@example.com')
        assert client.get('/api/v1/auth/me', headers=other_headers).json()['id'] > 1
        new_craft = client.post('/api/v1/products', headers=headers, json={**data, 'status': 'draft'})
        assert new_craft.status_code == 201
        assert new_craft.json()['id'] > product_id

    with TestClient(app) as client:
        assert client.get(new_url).content == image
        assert client.get('/api/v1/products').json() == [original]
        verify_report_limit_and_concurrent_decisions(client)
