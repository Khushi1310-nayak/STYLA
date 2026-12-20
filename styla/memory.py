"""Session memory.

Phase 0 keeps everything in-process, exactly like the notebook's
``GLOBAL_MEMORY`` dict. Phase 2 replaces this with a persistent store
(Supabase / Postgres) behind the same interface.
"""

from __future__ import annotations

from typing import Any

from styla.models import UserProfile


class SessionMemory:
    """In-process store for wardrobes, trend cache and activity logs."""

    def __init__(self) -> None:
        self.wardrobes: dict[str, UserProfile] = {}
        self.trends: list[str] = []
        self.logs: list[dict[str, Any]] = []

    def register_profile(self, profile: UserProfile) -> None:
        self.wardrobes[profile.user_id] = profile

    def get_profile(self, user_id: str) -> UserProfile:
        try:
            return self.wardrobes[user_id]
        except KeyError as exc:
            raise KeyError(f"Unknown user: {user_id}") from exc

    def record_outfit(
        self,
        user_id: str,
        log_entry: dict[str, Any],
        candidates: list[dict[str, Any]],
    ) -> None:
        """Append to the global log and to the user's outfit history."""
        self.logs.append(log_entry)
        self.get_profile(user_id).past_outfits.append(
            {"timestamp": log_entry.get("time"), "candidates": candidates}
        )
