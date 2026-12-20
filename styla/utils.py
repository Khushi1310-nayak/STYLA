"""Small deterministic helpers used across agents."""

from __future__ import annotations

from typing import Iterable, Sequence


def color_harmony_score(preferred_colors: Sequence[str], item_colors: Iterable[str]) -> int:
    """How many of the item colors match the user's preferred palette."""
    return sum(1 for color in item_colors if color in preferred_colors)


def formality_distance(user_goal_formality: int, item_formality: int) -> int:
    """Absolute distance between what the event needs and what the item is."""
    return abs(user_goal_formality - item_formality)


def weather_suggested_season_tags(temp_c: float) -> list[str]:
    """Map a temperature to season tags (same rules as the original notebook)."""
    if temp_c <= 10:
        return ["winter", "fall"]
    if temp_c <= 20:
        return ["spring", "fall"]
    return ["summer"]
