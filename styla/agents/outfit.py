"""Outfit agent: generates and ranks outfit candidates."""

from __future__ import annotations

import random
from typing import Any, Iterator, Sequence

from styla.agents.base import AgentBase
from styla.memory import SessionMemory
from styla.models import UserProfile, WardrobeItem
from styla.ranking.heuristics import score_outfit

# Hard cap so a large wardrobe can't explode the search space.
MAX_CANDIDATES = 500

# How many alternatives per category are mixed into the combinations.
MAX_OUTERS = 2
MAX_SHOES = 3
MAX_ACCESSORIES = 2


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

    def iter_combinations(self, wardrobe: Sequence[WardrobeItem]) -> Iterator[list[WardrobeItem]]:
        """Yield outfit combinations covering every category.

        Unlike the notebook version (which only ever used the first outer,
        shoe and accessory), this mixes several alternatives per category,
        includes shoes for one-piece outfits, and skips empty categories.
        """
        tops = [i for i in wardrobe if i.category in ("top", "onepiece")]
        bottoms = [i for i in wardrobe if i.category == "bottom"]
        outers = [i for i in wardrobe if i.category == "outer"]
        shoes = [i for i in wardrobe if i.category == "shoes"]
        accessories = [i for i in wardrobe if i.category == "accessory"]

        for top in tops:
            if top.category == "onepiece":
                for shoe in shoes[:MAX_SHOES] or [None]:
                    for accessory in accessories[:MAX_ACCESSORIES] or [None]:
                        yield [i for i in (top, shoe, accessory) if i is not None]
                continue
            for bottom in bottoms or [None]:
                for outer in outers[:MAX_OUTERS] or [None]:
                    for shoe in shoes[:MAX_SHOES] or [None]:
                        for accessory in accessories[:MAX_ACCESSORIES] or [None]:
                            yield [
                                i
                                for i in (top, bottom, outer, shoe, accessory)
                                if i is not None
                            ]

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
        LLM evaluator downstream uses it.
        """
        self.log("Generating outfit candidates")
        scoring = {
            "preferred_colors": color_ctx["colors"],
            "season_tags": weather_ctx["season_tags"],
            "goal_formality": event_ctx["goal_formality"],
        }

        seen: set[tuple[str, ...]] = set()
        candidates: list[dict[str, Any]] = []
        for items in self.iter_combinations(user_profile.wardrobe):
            key = tuple(item.id for item in items)
            if key in seen:
                continue
            seen.add(key)
            candidates.append({"items": items, "score": self._score(items, **scoring)})
            if len(candidates) >= MAX_CANDIDATES:
                break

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
