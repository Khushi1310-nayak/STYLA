"""Tool implementations exposed through the MCP server.

Kept separate from the MCP wiring so they can be unit-tested without the
MCP runtime.
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from styla.memory import SessionMemory
from styla.models import WardrobeItem
from styla.orchestrator import StylaOrchestrator
from styla.storage import Storage
from styla.tools.llm import LLMClient


class StylaTools:
    def __init__(self, storage: Storage, llm: LLMClient | None = None):
        self.storage = storage
        self.llm = llm

    def style_outfit(
        self,
        user_id: str,
        event_type: str = "casual",
        temp_c: float = 22,
        location: str | None = None,
    ) -> dict[str, Any]:
        profile = self.storage.get_or_create_user(user_id)
        if not profile.wardrobe:
            return {"error": "Wardrobe is empty - add items with add_wardrobe_item first."}
        memory = SessionMemory()
        memory.register_profile(profile)
        result = StylaOrchestrator(memory=memory, llm=self.llm).generate_outfits(
            user_id, event_type=event_type, temp_c=temp_c, location=location
        )
        outfit_id = self.storage.save_outfit(
            user_id,
            event_type=event_type,
            temp_c=result["weather"]["temp_c"],
            candidates=result["final_recommendations"],
            evaluation=result["evaluation"],
        )
        return {"outfit_id": outfit_id, **result}

    def add_wardrobe_item(
        self,
        user_id: str,
        label: str,
        category: str,
        color: str,
        season_tags: list[str] | None = None,
        formality: int = 1,
        image_path: str | None = None,
    ) -> dict[str, Any]:
        item = self.storage.add_wardrobe_item(
            user_id,
            WardrobeItem(
                id="",
                label=label,
                category=category,
                color=color,
                season_tags=season_tags or ["all"],
                formality=min(5, max(1, formality)),
                image_path=image_path,
            ),
        )
        return asdict(item)

    def list_wardrobe(self, user_id: str) -> list[dict[str, Any]]:
        return [asdict(item) for item in self.storage.list_wardrobe(user_id)]

    def outfit_history(self, user_id: str, limit: int = 10) -> list[dict[str, Any]]:
        return self.storage.list_history(user_id, limit=limit)

    def rate_outfit(
        self, user_id: str, outfit_id: int, rating: int, comment: str = ""
    ) -> dict[str, Any]:
        if rating not in (-1, 1):
            return {"error": "rating must be 1 (like) or -1 (dislike)"}
        try:
            feedback_id = self.storage.save_feedback(user_id, outfit_id, rating, comment)
        except KeyError as exc:
            return {"error": str(exc)}
        return {"feedback_id": feedback_id}
