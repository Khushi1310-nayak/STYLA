"""Offline evaluation harness for the STYLA agent pipeline.

Scores recommendation quality with deterministic metrics, optionally adds
an LLM judge, and aggregates results across a small golden set of requests.

From Python::

    from styla.eval_harness import golden_cases, run_suite
    report = run_suite(golden_cases())

From the CLI: ``python scripts/run_eval.py``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from statistics import mean
from typing import Any

from styla.memory import SessionMemory
from styla.models import UserProfile, WardrobeItem
from styla.orchestrator import StylaOrchestrator
from styla.prompt_library import load_prompt
from styla.tools.llm import LLMClient
from styla.utils import weather_suggested_season_tags

FORMALITY_BY_EVENT = {
    "casual": 1,
    "smart-casual": 2,
    "business": 3,
    "date": 4,
    "party": 4,
    "formal": 5,
}

METRIC_KEYS = (
    "complete",
    "accessorized",
    "formality_gap",
    "season_match",
    "diversity",
    "confidence",
    "pass",
)


@dataclass
class EvalCase:
    name: str
    profile: UserProfile
    event_type: str = "casual"
    temp_c: float = 22


@dataclass
class EvalResult:
    case: str
    metrics: dict[str, float]
    looks: list[dict[str, Any]] = field(default_factory=list)


def golden_cases() -> list[EvalCase]:
    """Small, diverse golden set covering different wardrobes and occasions."""
    minimalist = UserProfile(
        user_id="eval_minimal",
        preferred_colors=["white", "black", "beige"],
        body_shape="apple",
        wardrobe=[
            WardrobeItem("m1", "White Oxford Shirt", "top", "white", ["all"], 3),
            WardrobeItem("m2", "Beige Trousers", "bottom", "beige", ["spring", "summer"], 2),
            WardrobeItem("m3", "Black Loafers", "shoes", "black", ["all"], 3),
            WardrobeItem("m4", "Black Watch", "accessory", "black", ["all"], 2),
            WardrobeItem("m5", "Navy Blazer", "outer", "navy", ["fall", "winter"], 4),
        ],
    )
    summer = UserProfile(
        user_id="eval_summer",
        preferred_colors=["blue", "white"],
        wardrobe=[
            WardrobeItem("s1", "White Linen Shirt", "top", "white", ["summer"], 2),
            WardrobeItem("s2", "Blue Shorts", "bottom", "blue", ["summer"], 1),
            WardrobeItem("s3", "White Sneakers", "shoes", "white", ["all"], 1),
            WardrobeItem("s4", "Red Dress", "onepiece", "red", ["summer"], 5),
            WardrobeItem("s5", "Straw Hat", "accessory", "beige", ["summer"], 1),
        ],
    )
    evening = UserProfile(
        user_id="eval_evening",
        preferred_colors=["black", "gold"],
        body_shape="hourglass",
        wardrobe=[
            WardrobeItem("e1", "Silk Blouse", "top", "cream", ["all"], 3),
            WardrobeItem("e2", "Black Trousers", "bottom", "black", ["all"], 4),
            WardrobeItem("e3", "Heels", "shoes", "black", ["all"], 5),
            WardrobeItem("e4", "Gold Necklace", "accessory", "gold", ["all"], 4),
            WardrobeItem("e5", "Black Coat", "outer", "black", ["fall", "winter"], 4),
        ],
    )
    return [
        EvalCase("minimal office look", minimalist, "business", 18),
        EvalCase("summer party", summer, "party", 32),
        EvalCase("evening date", evening, "date", 12),
    ]


def _is_complete(look: dict[str, Any], wardrobe: dict[str, WardrobeItem]) -> bool:
    categories = {
        wardrobe[item_id].category
        for item_id in look.get("items", [])
        if item_id in wardrobe
    }
    upper = bool(categories & {"top", "onepiece"})
    lower = "bottom" in categories or "onepiece" in categories
    return upper and lower and "shoes" in categories


def score_result(case: EvalCase, result: dict[str, Any]) -> dict[str, float]:
    """Deterministic quality metrics for one styling result."""
    wardrobe = {item.id: item for item in case.profile.wardrobe}
    goal = FORMALITY_BY_EVENT.get(case.event_type, 2)
    season = weather_suggested_season_tags(case.temp_c)
    looks = result.get("final_recommendations") or []
    if not looks:
        return {key: 0.0 for key in METRIC_KEYS}

    complete = mean(1.0 if _is_complete(look, wardrobe) else 0.0 for look in looks)
    accessorized = mean(1.0 if look.get("accessory_suggestion") else 0.0 for look in looks)

    gaps: list[float] = []
    season_hits: list[float] = []
    for look in looks:
        items = [wardrobe[item_id] for item_id in look.get("items", []) if item_id in wardrobe]
        if not items:
            gaps.append(5.0)
            season_hits.append(0.0)
            continue
        gaps.append(abs(goal - mean(item.formality for item in items)))
        season_hits.append(
            mean(
                1.0
                if "all" in item.season_tags
                or any(tag in item.season_tags for tag in season)
                else 0.0
                for item in items
            )
        )

    metrics = {
        "complete": round(complete, 2),
        "accessorized": round(accessorized, 2),
        "formality_gap": round(mean(gaps), 2),
        "season_match": round(mean(season_hits), 2),
        "diversity": round(len({look.get("desc") for look in looks}) / len(looks), 2),
        "confidence": round(
            float((result.get("evaluation") or {}).get("confidence") or 0.0), 2
        ),
    }
    metrics["pass"] = (
        1.0
        if metrics["complete"] == 1.0
        and metrics["accessorized"] == 1.0
        and metrics["formality_gap"] <= 2.0
        else 0.0
    )
    return metrics


def run_suite(
    cases: list[EvalCase] | None = None,
    *,
    llm: LLMClient | None = None,
    seed: int = 7,
) -> dict[str, Any]:
    """Run every case through the orchestrator and aggregate the metrics."""
    cases = cases or golden_cases()
    results: list[EvalResult] = []
    for case in cases:
        memory = SessionMemory()
        memory.register_profile(case.profile)
        orchestrator = StylaOrchestrator(memory=memory, seed=seed, llm=llm)
        result = orchestrator.generate_outfits(
            case.profile.user_id, event_type=case.event_type, temp_c=case.temp_c
        )
        results.append(
            EvalResult(
                case=case.name,
                metrics=score_result(case, result),
                looks=result["final_recommendations"],
            )
        )
    summary = {
        key: round(mean(result.metrics[key] for result in results), 3)
        for key in METRIC_KEYS
    }
    return {"summary": summary, "results": results}


def judge_case(llm: LLMClient, case: EvalCase, result: EvalResult) -> dict[str, Any]:
    """Ask the LLM to grade one case's looks (adds cost, so it is opt-in)."""
    context = (
        f"Request: {case.event_type} outfit at {case.temp_c}C\n"
        f"Wardrobe colors: {', '.join(sorted({item.color for item in case.profile.wardrobe}))}\n\n"
        "Recommended looks:\n"
        + "\n".join(
            f"- {look['desc']} (accessory: {look.get('accessory_suggestion', 'none')})"
            for look in result.looks
        )
    )
    return llm.complete_json(context, system=load_prompt("judge"))
