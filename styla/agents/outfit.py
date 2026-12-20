"""Outfit agent: generates and ranks outfit candidates."""

from __future__ import annotations

import random
from typing import Any, Sequence

from styla.agents.base import AgentBase
from styla.memory import SessionMemory
from styla.models import UserProfile, WardrobeItem
from styla.ranking.heuristics import score_outfit


class OutfitAgent(AgentBase):
    def __init__(self, name: str, memory: SessionMemory, rng: random.Random | None = None):
        super().__init__(name, memory)
        self._rng = rng or random.Random()

    def _score(
        self,
        items: Sequence[WardrobeItem],
        *,
        preferred_colors: Sequence[str],
        season_tags: Sequence[str],
        goal_formality: int,
    ) -> float:
        return score_outfit(
            items,
            preferred_colors=preferred_colors,
            season_tags=season_tags,
            goal_formality=goal_formality,
            rng=self._rng,
        )

    def run(
        self,
        user_profile: UserProfile,
        event_ctx: dict[str, Any],
        trend_ctx: dict[str, Any],
        weather_ctx: dict[str, Any],
        color_ctx: dict[str, Any],
    ) -> dict[str, Any]:
        """Build combinations and keep the best ones.

        ``trend_ctx`` is accepted for interface parity with the notebook; the
        Phase 1 LLM agent will use it.
        """
        self.log("Generating outfit candidates")
        wardrobe = user_profile.wardrobe
        tops = [i for i in wardrobe if i.category in ("top", "onepiece")]
        bottoms = [i for i in wardrobe if i.category == "bottom"]
        outers = [i for i in wardrobe if i.category == "outer"]
        shoes = [i for i in wardrobe if i.category == "shoes"]
        accessories = [i for i in wardrobe if i.category == "accessory"]

        scoring = {
            "preferred_colors": color_ctx["colors"],
            "season_tags": weather_ctx["season_tags"],
            "goal_formality": event_ctx["goal_formality"],
        }

        candidates: list[dict[str, Any]] = []
        for top in tops:
            if top.category == "onepiece":
                items = [top] + ([accessories[0]] if accessories else [])
                candidates.append({"items": items, "score": self._score(items, **scoring)})
                continue
            for bottom in bottoms or [None]:
                items = [item for item in (top, bottom) if item is not None]
                if outers:
                    items.append(outers[0])
                if shoes:
                    items.append(shoes[0])
                if accessories:
                    items.append(accessories[0])
                candidates.append({"items": items, "score": self._score(items, **scoring)})

        candidates.sort(key=lambda c: c["score"], reverse=True)
        results = [
            {
                "desc": ", ".join(item.label for item in candidate["items"]),
                "score": round(candidate["score"], 2),
                "items": [item.id for item in candidate["items"]],
            }
            for candidate in candidates[:3]
        ]
        self.log(f"Top {len(results)} outfits generated")
        return {"candidates": results}
