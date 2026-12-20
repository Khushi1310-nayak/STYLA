import pytest
from fastapi.testclient import TestClient

from styla.api.app import create_app
from styla.storage.sqlite import SQLiteStorage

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
    return TestClient(create_app(storage=storage, llm=None))


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["storage"] == "SQLiteStorage"
    assert body["llm_providers"] == []


def test_wardrobe_crud(client):
    created = client.post("/users/u1/wardrobe", json=TOP)
    assert created.status_code == 201
    item = created.json()
    assert item["id"]

    listed = client.get("/users/u1/wardrobe").json()
    assert [entry["id"] for entry in listed] == [item["id"]]

    deleted = client.delete(f"/users/u1/wardrobe/{item['id']}")
    assert deleted.status_code == 204
    assert client.get("/users/u1/wardrobe").json() == []
    assert client.delete(f"/users/u1/wardrobe/{item['id']}").status_code == 404


def test_wardrobe_validation(client):
    assert client.post("/users/u1/wardrobe", json={"label": "Hat", "category": "hat"}).status_code == 422


def test_profile_update(client):
    response = client.put(
        "/users/u1/profile", json={"preferred_colors": ["blue"], "body_shape": "apple"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["preferred_colors"] == ["blue"]
    assert body["body_shape"] == "apple"


def test_stylize_history_feedback(client):
    client.post("/users/u1/wardrobe", json=TOP)
    client.post("/users/u1/wardrobe", json=BOTTOM)

    result = client.post("/stylize", json={"user_id": "u1", "event_type": "casual", "temp_c": 28})
    assert result.status_code == 200
    body = result.json()
    assert body["outfit_id"]
    assert body["final_recommendations"]
    assert body["evaluation"]["source"] == "heuristic"

    history = client.get("/users/u1/history").json()
    assert history[0]["outfit_id"] == body["outfit_id"]

    feedback = client.post(
        "/feedback", json={"user_id": "u1", "outfit_id": body["outfit_id"], "rating": 1}
    )
    assert feedback.status_code == 201

    missing = client.post("/feedback", json={"user_id": "u1", "outfit_id": 9999, "rating": 1})
    assert missing.status_code == 404


def test_stylize_requires_wardrobe(client):
    response = client.post("/stylize", json={"user_id": "empty-user"})
    assert response.status_code == 400
