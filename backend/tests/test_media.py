import pytest
from io import BytesIO
from random import Random
from PIL import Image
from fastapi.testclient import TestClient
from backend.main import app

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setenv('INDIGENOUSCRAFT_DB_PATH',str(tmp_path/'db.sqlite'))
    monkeypatch.setenv('INDIGENOUSCRAFT_MEDIA_DIR',str(tmp_path/'media'))
    with TestClient(app) as c:
        yield c

def auth(c):
    c.post('/api/v1/auth/register',json={'username':'uploader','email':'upload@example.com','password':'test-password-123'})
    r=c.post('/api/v1/auth/login',json={'email':'upload@example.com','password':'test-password-123'})
    return {'Authorization':'Bearer '+r.json()['access_token']}

def test_upload_requires_login_and_checks_type_and_size(client):
    output=BytesIO()
    Image.new('RGB',(3,3),(255,0,0)).save(output,format='PNG')
    png=output.getvalue()
    assert client.post('/api/v1/images',files={'file':('photo.png',png,'image/png')}).status_code==401
    h=auth(client)
    assert client.post('/api/v1/images',headers=h,files={'file':('x.svg',b'<svg/>','image/svg+xml')}).status_code==422
    assert client.post('/api/v1/images',headers=h,files={'file':('x.png',b'wrong','image/png')}).status_code==422
    assert client.post('/api/v1/images',headers=h,files={'file':('corrupt.png',png[:8]+b'fake-payload','image/png')}).status_code==422
    assert client.post('/api/v1/images',headers=h,files={'file':('x.png',b'\x89PNG\r\n\x1a\n'+b'a'*(25*1024*1024),'image/png')}).status_code==422
    res=client.post('/api/v1/images',headers=h,files={'file':('photo.png',png,'image/png')})
    assert res.status_code==201,res.text
    image_url=res.json()['image_url']
    assert client.get(image_url).content==png
    assert client.get('/media/../secret.txt').status_code==404


@pytest.mark.parametrize(('image_format', 'name', 'content_type'), [
    ('HEIF', 'IMG_001.heic', 'application/octet-stream'),
    ('JPEG', 'IMG_002.jpg', 'image/jpeg'),
])
def test_mobile_photo_is_resized_and_served_as_jpeg(client, image_format, name, content_type):
    source = BytesIO()
    if image_format == 'HEIF':
        image = Image.new('RGB', (3000, 2000), 'blue')
        image.save(source, format=image_format, quality=90)
    else:
        width, height = 3200, 2400
        image = Image.frombytes('RGB', (width, height), Random(42).randbytes(width * height * 3))
        image.save(source, format=image_format, quality=100)
        assert source.tell() > 5 * 1024 * 1024

    response = client.post('/api/v1/images', headers=auth(client),
                           files={'file': (name, source.getvalue(), content_type)})
    assert response.status_code == 201, response.text
    stored = client.get(response.json()['image_url'])
    assert stored.headers['content-type'] == 'image/jpeg'
    assert len(stored.content) <= 5 * 1024 * 1024
    with Image.open(BytesIO(stored.content)) as decoded:
        decoded.load()
        assert max(decoded.size) == 2560
