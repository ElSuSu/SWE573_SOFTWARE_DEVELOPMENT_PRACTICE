import sqlite3
import pytest
from fastapi.testclient import TestClient
from backend.db import open_db
from backend.main import app

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("INDIGENOUSCRAFT_DB_PATH", str(tmp_path / "test.db"))
    with TestClient(app) as test_client:
        yield test_client

def insert_product(db,name,status="published",deleted=False,kind=1):
    cursor=db.execute(
        """INSERT INTO products(name,product_type_id,cultural_story,origin_name,status,is_deleted)
           VALUES(?,?,?,?,?,?)""",
        (name,kind,"Historical context","Anatolia",status,int(deleted))
    )
    db.commit()
    return cursor.lastrowid

def test_product_types_are_initialized(client):
    res=client.get("/api/v1/product-types")
    assert res.status_code==200
    assert [item["name"] for item in res.json()]==["Kilim","Bowl","Bag","Necklace","Chess Set","Bath Mitt","Decorative Object","Sculpture","Decorative Plaque","Plate","Drinkware Set","Cosmetic Object","Other Craft"]

def test_draft_and_deleted_records_are_not_public(client):
    db=open_db()
    visible=insert_product(db,"Public Kilim")
    private=insert_product(db,"Private Kilim",status="draft")
    deleted=insert_product(db,"Deleted Kilim",deleted=True)
    db.close()
    res=client.get("/api/v1/products")
    assert res.status_code==200
    assert [item["id"] for item in res.json()]==[visible]
    assert client.get(f"/api/v1/products/{visible}").status_code==200
    assert client.get(f"/api/v1/products/{private}").status_code==404
    assert client.get(f"/api/v1/products/{deleted}").status_code==404

def test_filter_and_pagination(client):
    db=open_db()
    insert_product(db,"Geometric Kilim")
    insert_product(db,"Ceramic Bowl",kind=2)
    db.close()
    assert len(client.get("/api/v1/products",params={"q":"kilim"}).json())==1
    assert len(client.get("/api/v1/products",params={"product_type":"Bowl"}).json())==1
    assert len(client.get("/api/v1/products",params={"limit":1}).json())==1
    assert client.get("/api/v1/products",params={"limit":0}).status_code==422

def test_attribute_options_unique_per_definition(tmp_path):
    db=open_db(tmp_path/"attrs.db")
    ids = [
        db.execute("INSERT INTO attribute_definitions(product_type_id,name) VALUES(?,'Test motif') RETURNING id",
                   (kind,)).fetchone()['id']
        for kind in (1, 2)
    ]
    insert = "INSERT INTO attribute_options(attribute_definition_id,value) VALUES(?,?)"
    db.execute(insert, (ids[0], 'Diamond'))
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(insert, (ids[0], 'diamond'))
    db.execute(insert, (ids[1], 'diamond'))
    db.close()


def test_turkish_search_finds_names_categories_and_subtypes(client):
    types = client.get('/api/v1/product-types').json()
    cosmetic = next(item for item in types if item['name'] == 'Cosmetic Object')
    assert cosmetic['category'] == 'Personal care'
    db = open_db()
    product = insert_product(db, 'Mavi Örnek', kind=cosmetic['id'])
    option = db.execute("""SELECT o.id FROM attribute_options o
        JOIN attribute_definitions d ON d.id=o.attribute_definition_id
        WHERE d.product_type_id=? AND d.name='Subtype' AND o.value='Wet-activated lip color'""",
        (cosmetic['id'],)).fetchone()
    db.execute('INSERT INTO product_attribute_selections(product_id,option_id) VALUES(?,?)', (product, option['id']))
    db.commit()
    db.close()
    for query in ['mavi ornek', 'kozmetik objesi', 'Personal care', 'ruj']:
        result = client.get('/api/v1/products', params={'q': query}).json()
        assert [item['id'] for item in result] == [product]
        assert result[0]['subtype'] == 'Wet-activated lip color'
    assert client.get('/api/v1/products', params={'q': '%'}).json() == []
