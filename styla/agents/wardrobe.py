"""Wardrobe agent: inventory management."""

from __future__ import annotations

from typing import Any

from styla.agents.base import AgentBase
from styla.models import WardrobeItem


class WardrobeAgent(AgentBase):
    def run(self, user_id: str, **_: Any) -> dict[str, Any]:
        self.log("Fetching wardrobe")
        profile = self.memory.get_profile(user_id)
        by_category: dict[str, list[WardrobeItem]] = {}
        for item in profile.wardrobe:
            by_category.setdefault(item.category, []).append(item)
        return {"wardrobe": profile.wardrobe, "by_category": by_category}
