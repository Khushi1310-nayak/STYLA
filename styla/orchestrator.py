"""STYLA orchestrator: coordinates the agent team for one styling request."""

from __future__ import annotations

import logging
import random
import time
from typing import Any

from styla.agents.accessories import AccessoriesAgent
from styla.agents.color_body import ColorBodyAgent
from styla.agents.evaluator import EvaluationAgent
from styla.agents.event import EventAgent
from styla.agents.outfit import OutfitAgent
from styla.agents.trend import TrendAgent
from styla.agents.wardrobe import WardrobeAgent
from styla.agents.weather import WeatherAgent
from styla.memory import SessionMemory
from styla.tools.llm import LLMClient

logger = logging.getLogger("STYLA")


class StylaOrchestrator:
    """Runs the agent flow: wardrobe -> trends -> weather -> color -> event
    -> outfit candidates -> accessories -> evaluation -> memory.

    Pass an ``LLMClient`` to enable the LLM-powered agents. Without one
    (or when every provider fails) each agent uses its deterministic
    fallback, so the app never crashes on a dead free tier.
    """

    def __init__(
        self,
        memory: SessionMemory | None = None,
        seed: int | None = None,
        llm: LLMClient | None = None,
    ):
        self.memory = memory or SessionMemory()
        self.llm = llm
        rng = random.Random(seed)
        self.wardrobe_agent = WardrobeAgent("WardrobeAgent", self.memory)
        self.trend_agent = TrendAgent("TrendAgent", self.memory, llm=llm)
        self.weather_agent = WeatherAgent("WeatherAgent", self.memory)
        self.color_agent = ColorBodyAgent("ColorBodyAgent", self.memory, llm=llm)
        self.event_agent = EventAgent("EventAgent", self.memory)
        self.outfit_agent = OutfitAgent("OutfitAgent", self.memory, rng=rng)
        self.accessory_agent = AccessoriesAgent("AccessoriesAgent", self.memory, llm=llm)
        self.evaluator = EvaluationAgent("EvaluationAgent", self.memory, llm=llm)

    def generate_outfits(
        self,
        user_id: str,
        event_type: str = "casual",
        temp_c: float = 22,
        location: str | None = None,
        preference_context: str = "",
    ) -> dict[str, Any]:
        logger.info("STYLA Orchestrator: Start flow")
        self.wardrobe_agent.run(user_id)
        trends = self.trend_agent.run()
        weather = self.weather_agent.run(location=location, temp_c=temp_c)
        profile = self.memory.get_profile(user_id)
        color = self.color_agent.run(profile, occasion=event_type)
        event_ctx = self.event_agent.run(event_type=event_type)

        outfit_candidates = self.outfit_agent.run(profile, event_ctx, trends, weather, color)
        enhanced = self.accessory_agent.run(
            outfit_candidates["candidates"], event_type=event_type
        )["enhanced_candidates"]

        evaluation = self.evaluator.run(
            enhanced,
            event_type=event_type,
            weather=weather,
            trends=trends,
            preference_context=preference_context,
        )
        rank_order = {
            str(r.get("desc", "")): i for i, r in enumerate(evaluation.get("ranked", []))
        }
        enhanced.sort(key=lambda c: rank_order.get(str(c.get("desc", "")), len(rank_order)))

        log_entry = {
            "time": time.time(),
            "user": user_id,
            "event": event_type,
            "temp_c": weather["temp_c"],
            "top_candidates": enhanced,
            "evaluation": evaluation,
        }
        self.memory.record_outfit(user_id, log_entry, enhanced)

        logger.info("STYLA Orchestrator: Completed flow")
        return {
            "final_recommendations": enhanced,
            "evaluation": evaluation,
            "weather": weather,
            "trends": trends,
        }
