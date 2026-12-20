"""Run the STYLA demo - the same two flows as the original Kaggle notebook.

Usage (from the repository root):

    python demo.py

Uses the LLM agents when at least one provider key is configured in .env,
otherwise falls back to the deterministic agents.
"""

from __future__ import annotations

import logging
import sys
from typing import Any

from styla.config import load_env
from styla.demo_data import demo_profile
from styla.evaluation import evaluate_recommendations
from styla.orchestrator import StylaOrchestrator
from styla.tools.llm import LLMClient


def pretty_outfit_output(demo: dict[str, Any], title: str = "") -> None:
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

    weather = demo["weather"]
    trends = demo["trends"]["trends"]
    outfits = demo["final_recommendations"]
    evaluation = demo.get("evaluation", {})

    print(f"\n Weather: {weather['temp_c']}°C ({', '.join(weather['season_tags'])}) [{weather.get('source', 'mock')}]")
    print(f" Trends Considered: {', '.join(trends)} [{demo['trends'].get('source', 'mock')}]")

    print("\n Outfit Recommendations:")
    for i, outfit in enumerate(outfits, start=1):
        print(f"\n  #{i}. {outfit['desc']}")
        print(f"       Score: {outfit['score']}")
        print(f"       Accessory Suggestion: {outfit['accessory_suggestion']}")
        if outfit.get("makeup"):
            print(f"       Makeup: {outfit['makeup']} | Hair: {outfit.get('hair', '')}")
        if outfit.get("rationale"):
            print(f"       Why: {outfit['rationale']}")
        print(f"       Items: {', '.join(outfit['items'])}")

    if evaluation:
        print(f"\n Evaluation: winner -> {evaluation.get('winner')}")
        print(f" Confidence: {evaluation.get('confidence')} [{evaluation.get('source')}]")

    print("\n" + "=" * 70)


def main() -> None:
    # LLM output often contains typographic characters (e.g. non-breaking
    # hyphens) that the legacy Windows console encoding cannot print.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s - %(message)s")
    load_env()

    llm = LLMClient.from_env()
    providers = ", ".join(llm.provider_names) if llm else "none (offline mode)"
    print(f"LLM providers: {providers}")

    orch = StylaOrchestrator(seed=42, llm=llm)
    orch.memory.register_profile(demo_profile())

    demo1 = orch.generate_outfits("user_001", event_type="casual", temp_c=28)  # warm casual day
    demo2 = orch.generate_outfits("user_001", event_type="date", temp_c=12)  # cool date night

    pretty_outfit_output(demo1, "Demo 1 - Warm Casual Day")
    pretty_outfit_output(demo2, "Demo 2 - Cool Date Night")

    print("Evaluation (demo1):", evaluate_recommendations(demo1["final_recommendations"]))
    print("Evaluation (demo2):", evaluate_recommendations(demo2["final_recommendations"]))


if __name__ == "__main__":
    main()
