import base64
import json

import pytest
from fastapi.testclient import TestClient

from styla.agents.wardrobe_vision import WardrobeVisionAgent
from styla.api.app import create_app
from styla.media import LocalMediaStore
from styla.memory import SessionMemory
from styla.storage.sqlite import SQLiteStorage

PNG_1PX = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)

API_KEY = "test-key"
AUTH = {"X-API-Key": API_KEY}

TAGS = {
    "label": "White Linen Shirt",
    "category": "top",
    "color": "white",
    "season_tags": ["summer", "spring"],
    "formality": 2,
    "confidence": 0.91,
}


class FakeVisionLLM:
    """Duck-typed LLMClient stand-in - no network."""

    providers = ["fake"]

    def __init__(self, payload: dict):
        self.payload = payload

    def complete_vision(self, prompt, image_bytes, mime_type="image/jpeg", **kwargs) -> str:
        return json.dumps(self.payload)


def _app(tmp_path, llm):
    return create_app(
        storage=SQLiteStorage(tmp_path / "api.db"),
        llm=llm,
        api_key=API_KEY,
        uploads_dir=tmp_path / "uploads",
        media_store=LocalMediaStore(tmp_path / "uploads"),
        jwt_secret="",
        rate_limit_per_minute=0,
    )


def test_agent_validates_tags():
    agent = WardrobeVisionAgent(
        "WardrobeVisionAgent", SessionMemory(), llm=FakeVisionLLM(TAGS)
    )
    draft = agent.run(PNG_1PX, mime_type="image/png")
    assert draft["category"] == "top"
    assert draft["season_tags"] == ["summer", "spring"]
    assert draft["confidence"] == 0.91


def test_agent_clamps_bad_values():
    payload = {**TAGS, "formality": 99, "season_tags": ["monsoon"], "confidence": 3.2}
    agent = WardrobeVisionAgent(
        "WardrobeVisionAgent", SessionMemory(), llm=FakeVisionLLM(payload)
    )
    draft = agent.run(PNG_1PX)
    assert draft["formality"] == 5
    assert draft["season_tags"] == ["all"]
    assert draft["confidence"] == 1.0


def test_agent_rejects_unknown_category():
    agent = WardrobeVisionAgent(
        "WardrobeVisionAgent", SessionMemory(), llm=FakeVisionLLM({**TAGS, "category": "hat"})
    )
    with pytest.raises(ValueError):
        agent.run(PNG_1PX)


def test_agent_without_llm_raises():
    agent = WardrobeVisionAgent("WardrobeVisionAgent", SessionMemory(), llm=None)
    with pytest.raises(RuntimeError):
        agent.run(PNG_1PX)


def test_scan_endpoint(tmp_path):
    client = TestClient(_app(tmp_path, FakeVisionLLM(TAGS)))

    response = client.post(
        "/users/u1/wardrobe/scan",
        files={"file": ("shirt.png", PNG_1PX, "image/png")},
        headers=AUTH,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["label"] == "White Linen Shirt"
    assert body["image_path"].endswith(".png")
    assert (tmp_path / "uploads" / body["image_path"]).exists()

    # the saved file is served back under /media
    media = client.get(f"/media/{body['image_path']}")
    assert media.status_code == 200
    assert media.content == PNG_1PX


def test_scan_endpoint_rejects_non_image(tmp_path):
    client = TestClient(_app(tmp_path, FakeVisionLLM(TAGS)))
    response = client.post(
        "/users/u1/wardrobe/scan",
        files={"file": ("notes.txt", b"hello", "text/plain")},
        headers=AUTH,
    )
    assert response.status_code == 415


def test_scan_endpoint_without_llm(tmp_path):
    client = TestClient(_app(tmp_path, None))
    response = client.post(
        "/users/u1/wardrobe/scan",
        files={"file": ("shirt.png", PNG_1PX, "image/png")},
        headers=AUTH,
    )
    assert response.status_code == 503
    # failed tagging must not leave orphaned files behind
    assert list((tmp_path / "uploads").iterdir()) == []
