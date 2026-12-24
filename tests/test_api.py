import pytest
from fastapi.testclient import TestClient

from styla.api.app import create_app
from styla.media import LocalMediaStore
from styla.storage.sqlite import SQLiteStorage

API_KEY = "test-key"
AUTH = {"X-API-Key": API_KEY}

TOP = {
    "label": "White T-shirt",
    "category": "top",
    "color": "white",
    "season_tags": ["summer"],
    "formality": 1,
}
BOTTOM = {"label": "Blue Jeans", "category": "bottom", "color": "blue", "formality": 1}


@pytest.fixture
def client(tmp_path):
    storage = SQLiteStorage(tmp_path / "api.db")
    return TestClient(
        create_app(
            storage=storage,
            llm=None,
            api_key=API_KEY,
            uploads_dir=tmp_path / "uploads",
            media_store=LocalMediaStore(tmp_path / "uploads"),
            jwt_secret="",
            rate_limit_per_minute=0,
        )
    )


def test_health_is_public(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["storage"] == "SQLiteStorage"
    assert body["llm_providers"] == []


def test_endpoints_require_api_key(client):
    assert client.get("/users/u1/wardrobe").status_code == 401
    assert (
        client.get("/users/u1/wardrobe", headers={"X-API-Key": "wrong"}).status_code == 401
    )
    assert client.get("/users/u1/wardrobe", headers=AUTH).status_code == 200


def test_app_refuses_to_start_without_key(tmp_path, monkeypatch):
    monkeypatch.delenv("STYLA_API_KEY", raising=False)
    with pytest.raises(RuntimeError):
        create_app(storage=SQLiteStorage(tmp_path / "api.db"), llm=None, api_key=None)


def test_wardrobe_crud(client):
    created = client.post("/users/u1/wardrobe", json=TOP, headers=AUTH)
    assert created.status_code == 201
    item = created.json()
    assert item["id"]

    listed = client.get("/users/u1/wardrobe", headers=AUTH).json()
    assert [entry["id"] for entry in listed] == [item["id"]]

    deleted = client.delete(f"/users/u1/wardrobe/{item['id']}", headers=AUTH)
    assert deleted.status_code == 204
    assert client.get("/users/u1/wardrobe", headers=AUTH).json() == []
    assert client.delete(f"/users/u1/wardrobe/{item['id']}", headers=AUTH).status_code == 404


def test_wardrobe_validation(client):
    response = client.post(
        "/users/u1/wardrobe", json={"label": "Hat", "category": "hat"}, headers=AUTH
    )
    assert response.status_code == 422


def test_profile_get_and_update(client):
    empty = client.get("/users/u1/profile", headers=AUTH)
    assert empty.status_code == 200
    assert empty.json()["preferred_colors"] == []
    assert empty.json()["wardrobe_size"] == 0

    response = client.put(
        "/users/u1/profile",
        json={"preferred_colors": ["blue"], "body_shape": "apple"},
        headers=AUTH,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["preferred_colors"] == ["blue"]
    assert body["body_shape"] == "apple"

    fetched = client.get("/users/u1/profile", headers=AUTH).json()
    assert fetched["preferred_colors"] == ["blue"]
    assert fetched["body_shape"] == "apple"


def test_stylize_history_feedback(client):
    client.post("/users/u1/wardrobe", json=TOP, headers=AUTH)
    client.post("/users/u1/wardrobe", json=BOTTOM, headers=AUTH)

    result = client.post(
        "/stylize",
        json={"user_id": "u1", "event_type": "casual", "temp_c": 28},
        headers=AUTH,
    )
    assert result.status_code == 200
    body = result.json()
    assert body["outfit_id"]
    assert body["final_recommendations"]
    assert body["evaluation"]["source"] == "heuristic"

    history = client.get("/users/u1/history", headers=AUTH).json()
    assert history[0]["outfit_id"] == body["outfit_id"]

    feedback = client.post(
        "/feedback",
        json={"user_id": "u1", "outfit_id": body["outfit_id"], "rating": 1},
        headers=AUTH,
    )
    assert feedback.status_code == 201

    missing = client.post(
        "/feedback", json={"user_id": "u1", "outfit_id": 9999, "rating": 1}, headers=AUTH
    )
    assert missing.status_code == 404


def test_stylize_requires_wardrobe(client):
    response = client.post("/stylize", json={"user_id": "empty-user"}, headers=AUTH)
    assert response.status_code == 400


def test_api_key_lifecycle(client):
    created = client.post(
        "/keys", json={"name": "playground", "user_id": "u1"}, headers=AUTH
    )
    assert created.status_code == 201
    record = created.json()
    assert record["key"].startswith("sty_")
    assert record["prefix"] == record["key"][:12]
    assert record["user_id"] == "u1"

    generated = {"X-API-Key": record["key"]}
    # Bound keys work on their own user's endpoints...
    assert client.get("/users/u1/wardrobe", headers=generated).status_code == 200
    # ...but not anyone else's, and cannot manage keys.
    assert client.get("/users/other/wardrobe", headers=generated).status_code == 403
    assert client.get("/keys", headers=generated).status_code == 401

    listed = client.get("/keys", headers=AUTH).json()
    assert listed[0]["id"] == record["id"]
    assert "key" not in listed[0]

    assert client.delete(f"/keys/{record['id']}", headers=AUTH).status_code == 204
    assert client.get("/users/u1/wardrobe", headers=generated).status_code == 401
    assert client.delete(f"/keys/{record['id']}", headers=AUTH).status_code == 404
