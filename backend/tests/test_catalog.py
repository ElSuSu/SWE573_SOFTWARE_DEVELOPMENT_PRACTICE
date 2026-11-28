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
    assert [item["name"] for item in res.json()]==["Kilim","Bowl","Bag","Necklace","Chess Set"]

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
    db.execute("INSERT INTO attribute_definitions(product_type_id,name) VALUES(1,'Pattern')")
    db.execute("INSERT INTO attribute_definitions(product_type_id,name) VALUES(2,'Pattern')")
    db.execute("INSERT INTO attribute_options(attribute_definition_id,value) VALUES(1,'Diamond')")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO attribute_options(attribute_definition_id,value) VALUES(1,'diamond')")
    db.execute("INSERT INTO attribute_options(attribute_definition_id,value) VALUES(2,'diamond')")
    db.close()
