"""Lightweight evaluation of outfit recommendations."""

from __future__ import annotations

from typing import Any


def evaluate_recommendations(recommendations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Mark the better half of the recommendations as passing.

    The heuristic score is a relative ranking signal, not a calibrated
    quality score, so a fixed threshold is meaningless. An outfit passes
    when it has an accessory suggestion and ranks in the top half.
    Phase 5 replaces this with an LLM judge.
    """
    if not recommendations:
        return []
    order = sorted(
        range(len(recommendations)),
        key=lambda index: recommendations[index].get("score", 0),
        reverse=True,
    )
    cutoff = max(1, len(recommendations) // 2)
    keep = set(order[:cutoff])
    return [
        {
            "desc": rec.get("desc"),
            "pass": index in keep and "accessory_suggestion" in rec,
        }
        for index, rec in enumerate(recommendations)
    ]
