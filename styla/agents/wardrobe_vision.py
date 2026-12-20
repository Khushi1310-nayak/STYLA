"""Wardrobe vision agent: turns a clothing photo into wardrobe tags.

Phase 3: uses a vision-capable LLM (Gemini Flash by default) and validates
the JSON before it reaches the API. The result is a draft for the user to
confirm - nothing is saved to the wardrobe here.
"""

from __future__ import annotations

from typing import Any

from styla.agents.base import AgentBase
from styla.memory import SessionMemory
from styla.prompt_library import load_prompt
from styla.tools.llm import LLMClient, extract_json

ALLOWED_CATEGORIES = {"top", "bottom", "outer", "onepiece", "shoes", "accessory"}
ALLOWED_SEASONS = {"spring", "summer", "fall", "winter", "all"}


class WardrobeVisionAgent(AgentBase):
    def __init__(self, name: str, memory: SessionMemory, llm: LLMClient | None = None):
        super().__init__(name, memory)
        self.llm = llm

    def run(
        self, image_bytes: bytes, mime_type: str = "image/jpeg", **_: Any
    ) -> dict[str, Any]:
        if not (self.llm and self.llm.providers):
            raise RuntimeError("No LLM providers configured for vision tagging")

        self.log("Analyzing wardrobe photo")
        raw = self.llm.complete_vision(
            "Identify the clothing item or accessory in this photo.",
            image_bytes,
            mime_type,
            system=load_prompt("wardrobe_scan"),
        )
        data = extract_json(raw)

        if data.get("error"):
            raise ValueError(f"Image rejected: {data['error']}")

        category = str(data.get("category", "")).lower().strip()
        if category not in ALLOWED_CATEGORIES:
            raise ValueError(f"Vision model returned an unknown category: {category!r}")

        season_tags = [
            str(tag).lower()
            for tag in data.get("season_tags", [])
            if str(tag).lower() in ALLOWED_SEASONS
        ] or ["all"]

        try:
            formality = min(5, max(1, int(data.get("formality", 1))))
        except (TypeError, ValueError):
            formality = 1

        try:
            confidence = min(1.0, max(0.0, float(data.get("confidence", 0.5))))
        except (TypeError, ValueError):
            confidence = 0.5

        return {
            "label": str(data.get("label") or "Untitled item").strip(),
            "category": category,
            "color": str(data.get("color") or "unknown").lower().strip(),
            "season_tags": season_tags,
            "formality": formality,
            "confidence": round(confidence, 2),
        }
