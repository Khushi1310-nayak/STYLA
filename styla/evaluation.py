"""Lightweight evaluation of outfit recommendations."""

from __future__ import annotations

from typing import Any


def evaluate_recommendations(recommendations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Same pass/fail rules as the notebook.

    Phase 1 upgrades this to an LLM-as-judge that scores style coherence,
    occasion fit and color harmony with a written rationale.
    """
    results = []
    for rec in recommendations:
        score_ok = rec.get("score", 0) > 1.0 if "score" in rec else True
        has_accessory = "accessory_suggestion" in rec
        results.append({"desc": rec.get("desc"), "pass": score_ok and has_accessory})
    return results
