from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
AUTH = {"Authorization": "Bearer pilot-token"}


def test_health_is_public():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_items_require_auth():
    assert client.get("/items").status_code == 401
    assert client.post("/items", json={"name": "x", "price": 1}).status_code == 401


def test_create_list_and_get_item():
    created = client.post(
        "/items",
        headers=AUTH,
        json={"name": "coffee", "description": "latte", "price": 550},
    )
    assert created.status_code == 201
    item = created.json()
    assert item["name"] == "coffee"

    listed = client.get("/items", headers=AUTH)
    assert listed.status_code == 200
    assert any(row["id"] == item["id"] for row in listed.json())

    fetched = client.get(f"/items/{item['id']}", headers=AUTH)
    assert fetched.status_code == 200
    assert fetched.json() == item


def test_missing_item_returns_404():
    assert client.get("/items/999999", headers=AUTH).status_code == 404
