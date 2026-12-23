from styla.models import WardrobeItem
from styla.storage.sqlite import SQLiteStorage


def test_user_and_wardrobe_roundtrip(tmp_path):
    storage = SQLiteStorage(tmp_path / "s.db")

    profile = storage.get_or_create_user("u1")
    assert profile.wardrobe == []

    stored = storage.add_wardrobe_item(
        "u1", WardrobeItem("", "Jeans", "bottom", "blue", ["all"], 1)
    )
    assert stored.id, "storage should generate an id"

    profile = storage.get_or_create_user("u1")
    assert [item.id for item in profile.wardrobe] == [stored.id]
    assert profile.wardrobe[0].season_tags == ["all"]

    assert storage.delete_wardrobe_item("u1", stored.id) is True
    assert storage.delete_wardrobe_item("u1", stored.id) is False
    assert storage.list_wardrobe("u1") == []


def test_preferences_update(tmp_path):
    storage = SQLiteStorage(tmp_path / "s.db")
    storage.get_or_create_user("u1")

    profile = storage.update_user_preferences(
        "u1", preferred_colors=["blue"], body_shape="apple"
    )
    assert profile.preferred_colors == ["blue"]
    assert profile.body_shape == "apple"

    # partial update keeps existing values
    profile = storage.update_user_preferences("u1", disliked_items=["neon"])
    assert profile.preferred_colors == ["blue"]
    assert profile.disliked_items == ["neon"]


def test_outfit_and_feedback(tmp_path):
    storage = SQLiteStorage(tmp_path / "s.db")
    storage.get_or_create_user("u1")

    outfit_id = storage.save_outfit(
        "u1",
        event_type="casual",
        temp_c=28,
        candidates=[{"desc": "White tee"}],
        evaluation={"winner": "White tee"},
    )
    history = storage.list_history("u1")
    assert history[0]["outfit_id"] == outfit_id
    assert history[0]["candidates"] == [{"desc": "White tee"}]

    feedback_id = storage.save_feedback("u1", outfit_id, 1, "nice")
    assert feedback_id > 0

    try:
        storage.save_feedback("u1", 9999, 1)
    except KeyError:
        pass
    else:  # pragma: no cover
        raise AssertionError("expected KeyError for unknown outfit")


def test_data_survives_reconnect(tmp_path):
    path = tmp_path / "s.db"
    first = SQLiteStorage(path)
    first.get_or_create_user("u1")
    first.add_wardrobe_item("u1", WardrobeItem("x1", "Coat", "outer", "black", ["winter"], 4))
    first.close()

    second = SQLiteStorage(path)
    assert [item.label for item in second.list_wardrobe("u1")] == ["Coat"]


def test_list_feedback(tmp_path):
    storage = SQLiteStorage(tmp_path / "s.db")
    storage.get_or_create_user("u1")
    outfit_id = storage.save_outfit(
        "u1",
        event_type="casual",
        temp_c=28,
        candidates=[{"desc": "White tee, Jeans"}],
        evaluation={},
    )
    storage.save_feedback("u1", outfit_id, 1, "loved it")

    rows = storage.list_feedback("u1")
    assert rows[0]["rating"] == 1
    assert rows[0]["comment"] == "loved it"
    assert rows[0]["looks"] == ["White tee, Jeans"]


def test_api_key_storage(tmp_path):
    storage = SQLiteStorage(tmp_path / "s.db")

    record = storage.create_api_key("test", "hash1", "sty_abc")
    assert storage.find_api_key("hash1")["id"] == record["id"]

    storage.touch_api_key(record["id"])
    assert storage.list_api_keys()[0]["last_used_at"] is not None

    assert storage.delete_api_key(record["id"]) is True
    assert storage.find_api_key("hash1") is None
    assert storage.list_api_keys() == []
    assert storage.delete_api_key(record["id"]) is False


def test_build_storage_backend_override(monkeypatch):
    from styla.storage import build_storage
    from styla.storage.supabase import SupabaseStorage

    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "secret")
    monkeypatch.setenv("STYLA_DB_PATH", ":memory:")

    monkeypatch.setenv("STORAGE_BACKEND", "sqlite")
    assert isinstance(build_storage(), SQLiteStorage)

    monkeypatch.delenv("STORAGE_BACKEND")
    assert isinstance(build_storage(), SupabaseStorage)
