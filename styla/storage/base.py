"""Storage interface shared by the SQLite and Supabase backends."""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from styla.models import UserProfile, WardrobeItem


@runtime_checkable
class Storage(Protocol):
    """Persistence contract for users, wardrobes, outfits and feedback."""

    def get_or_create_user(self, user_id: str) -> UserProfile: ...

    def update_user_preferences(
        self,
        user_id: str,
        *,
        preferred_colors: list[str] | None = None,
        disliked_items: list[str] | None = None,
        body_shape: str | None = None,
    ) -> UserProfile: ...

    def list_wardrobe(self, user_id: str) -> list[WardrobeItem]: ...

    def add_wardrobe_item(self, user_id: str, item: WardrobeItem) -> WardrobeItem: ...

    def delete_wardrobe_item(self, user_id: str, item_id: str) -> bool: ...

    def save_outfit(
        self,
        user_id: str,
        *,
        event_type: str,
        temp_c: float,
        candidates: list[dict[str, Any]],
        evaluation: dict[str, Any],
    ) -> int: ...

    def list_history(self, user_id: str, limit: int = 20) -> list[dict[str, Any]]: ...

    def list_feedback(self, user_id: str, limit: int = 50) -> list[dict[str, Any]]: ...

    def save_feedback(
        self, user_id: str, outfit_id: int, rating: int, comment: str = ""
    ) -> int: ...

    # -- API keys ---------------------------------------------------------

    def create_api_key(
        self, name: str, key_hash: str, prefix: str, user_id: str | None = None
    ) -> dict[str, Any]: ...

    def list_api_keys(self) -> list[dict[str, Any]]: ...

    def find_api_key(self, key_hash: str) -> dict[str, Any] | None: ...

    def touch_api_key(self, key_id: str) -> None: ...

    def delete_api_key(self, key_id: str) -> bool: ...
