"""Live integration tests for the Supabase storage backend.

Skipped by default (see ``addopts`` in pyproject.toml). Run with:

    python -m pytest -m integration -q

Requires ``SUPABASE_URL`` and ``SUPABASE_KEY`` (from .env or the environment)
and the tables from ``supabase/schema.sql``. Every test creates its own
throwaway user and deletes it afterwards.
"""

from __future__ import annotations

import uuid

import pytest
import requests

from styla.config import get_env, load_env
from styla.models import WardrobeItem
from styla.storage.supabase import SupabaseStorage

load_env()

SUPABASE_CONFIGURED = bool(get_env("SUPABASE_URL") and get_env("SUPABASE_KEY"))

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not SUPABASE_CONFIGURED, reason="Supabase credentials not configured"
    ),
]


@pytest.fixture
def storage() -> SupabaseStorage:
    return SupabaseStorage(get_env("SUPABASE_URL"), get_env("SUPABASE_KEY"))


@pytest.fixture
def user_id(storage):
    user = f"itest_{uuid.uuid4().hex[:8]}"
    yield user
    # Cleanup: feedback first, then outfits (FK cascade), wardrobe, user.
    base_url = storage.base_url
    headers = storage._headers()
    for table in ("feedback", "outfits", "wardrobe_items", "users"):
        requests.delete(
            f"{base_url}/{table}",
            params={"user_id": f"eq.{user}"},
            headers=headers,
            timeout=30,
        )


def test_user_wardrobe_outfit_feedback_roundtrip(storage, user_id):
    profile = storage.get_or_create_user(user_id)
    assert profile.user_id == user_id
    assert profile.wardrobe == []

    item = storage.add_wardrobe_item(
        user_id, WardrobeItem("", "Silk Blouse", "top", "cream", ["summer"], 2)
    )
    assert item.id
    assert [entry.id for entry in storage.list_wardrobe(user_id)] == [item.id]

    outfit_id = storage.save_outfit(
        user_id,
        event_type="date",
        temp_c=24,
        candidates=[{"desc": "Silk Blouse"}],
        evaluation={"winner": "Silk Blouse"},
    )
    history = storage.list_history(user_id)
    assert history[0]["outfit_id"] == outfit_id

    feedback_id = storage.save_feedback(user_id, outfit_id, 1, "integration test")
    assert feedback_id > 0

    feedback_rows = storage.list_feedback(user_id)
    assert feedback_rows[0]["outfit_id"] == outfit_id
    assert feedback_rows[0]["looks"] == ["Silk Blouse"]

    assert storage.delete_wardrobe_item(user_id, item.id) is True
    assert storage.list_wardrobe(user_id) == []
