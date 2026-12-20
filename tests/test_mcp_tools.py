from styla.mcp_tools import StylaTools
from styla.storage.sqlite import SQLiteStorage


def _tools(tmp_path) -> StylaTools:
    return StylaTools(SQLiteStorage(tmp_path / "mcp.db"), llm=None)


def test_add_and_list_wardrobe(tmp_path):
    tools = _tools(tmp_path)
    item = tools.add_wardrobe_item("u1", "White Shirt", "top", "white", ["summer"], 2)
    assert item["id"]

    listed = tools.list_wardrobe("u1")
    assert [entry["label"] for entry in listed] == ["White Shirt"]
    assert listed[0]["formality"] == 2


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
