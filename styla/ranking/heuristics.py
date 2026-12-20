"""Deterministic outfit scoring.

This is the notebook's heuristic, isolated so it can serve as the fallback
ranker when the LLM reranker (Phase 1) is unavailable or a free-tier quota is
exhausted.
"""

from __future__ import annotations

import random
from typing import Sequence

from styla.models import WardrobeItem
from styla.utils import color_harmony_score, formality_distance


def score_outfit(
    items: Sequence[WardrobeItem],
    *,
    preferred_colors: Sequence[str],
    season_tags: Sequence[str],
    goal_formality: int,
    rng: random.Random,
) -> float:
    colors = [item.color for item in items]
    harmony = color_harmony_score(preferred_colors, colors)
    season_matches = sum(
        1 for item in items if any(tag in item.season_tags for tag in season_tags)
    )
    formality_penalty = sum(
        formality_distance(goal_formality, item.formality) for item in items
    )
    return harmony * 2 + season_matches - formality_penalty * 0.5 + rng.uniform(0, 1)
