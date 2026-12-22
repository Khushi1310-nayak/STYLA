import base64
import json

from styla.mcp_tools import StylaTools
from styla.storage.sqlite import SQLiteStorage

PNG_1PX = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


class FakeVisionLLM:
    providers = ["fake"]

    def __init__(self, payload: dict):
        self.payload = payload

    def complete_vision(self, prompt, image_bytes, mime_type="image/jpeg", **kwargs) -> str:
        return json.dumps(self.payload)

    def complete_json(self, prompt, *, system=None, **kwargs) -> dict:
        return dict(self.payload)


def _tools(tmp_path, llm=None) -> StylaTools:
    return StylaTools(SQLiteStorage(tmp_path / "mcp.db"), llm=llm)


def test_add_and_list_wardrobe(tmp_path):
    tools = _tools(tmp_path)
    item = tools.add_wardrobe_item("u1", "White Shirt", "top", "white", ["summer"], 2)
    assert item["id"]

    listed = tools.list_wardrobe("u1")
    assert [entry["label"] for entry in listed] == ["White Shirt"]
    assert listed[0]["formality"] == 2


def test_remove_wardrobe_item(tmp_path):
    tools = _tools(tmp_path)
    item = tools.add_wardrobe_item("u1", "White Shirt", "top", "white")

    assert tools.remove_wardrobe_item("u1", item["id"]) == {"deleted": item["id"]}
    assert "error" in tools.remove_wardrobe_item("u1", item["id"])
    assert tools.list_wardrobe("u1") == []


def test_update_profile(tmp_path):
    tools = _tools(tmp_path)
    profile = tools.update_profile("u1", preferred_colors=["blue"], body_shape="apple")
    assert profile["preferred_colors"] == ["blue"]
    assert profile["body_shape"] == "apple"
    assert profile["wardrobe_size"] == 0


def test_scan_wardrobe_photo(tmp_path):
    image = tmp_path / "shirt.png"
    image.write_bytes(PNG_1PX)
    llm = FakeVisionLLM(
        {
            "label": "White Linen Shirt",
            "category": "top",
            "color": "white",
            "season_tags": ["summer"],
            "formality": 2,
            "confidence": 0.9,
        }
    )
    tools = _tools(tmp_path, llm=llm)

    draft = tools.scan_wardrobe_photo("u1", str(image), uploads_dir=tmp_path / "uploads")

    assert draft["label"] == "White Linen Shirt"
    assert (tmp_path / "uploads" / draft["image_path"]).exists()


def test_scan_wardrobe_photo_errors(tmp_path):
    tools = _tools(tmp_path)
    assert "error" in tools.scan_wardrobe_photo("u1", str(tmp_path / "missing.png"))

    text_file = tmp_path / "notes.txt"
    text_file.write_text("hello")
    assert "error" in tools.scan_wardrobe_photo("u1", str(text_file))


def test_style_outfit_saves_history(tmp_path):
    tools = _tools(tmp_path)
    tools.add_wardrobe_item("u1", "White Shirt", "top", "white")
    tools.add_wardrobe_item("u1", "Blue Jeans", "bottom", "blue")

    result = tools.style_outfit("u1", event_type="casual", temp_c=28)
    assert result["outfit_id"]
    assert result["final_recommendations"]

    history = tools.outfit_history("u1")
    assert history[0]["outfit_id"] == result["outfit_id"]


def test_style_outfit_requires_wardrobe(tmp_path):
    tools = _tools(tmp_path)
    assert "error" in tools.style_outfit("nobody")


def test_rate_outfit(tmp_path):
    tools = _tools(tmp_path)
    tools.add_wardrobe_item("u1", "White Shirt", "top", "white")
    outfit_id = tools.style_outfit("u1")["outfit_id"]

    assert tools.rate_outfit("u1", outfit_id, 1, "love it")["feedback_id"] > 0
    assert "error" in tools.rate_outfit("u1", outfit_id, 5)
    assert "error" in tools.rate_outfit("u1", 9999, 1)
