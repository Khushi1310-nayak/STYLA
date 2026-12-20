"""Trend agent.

Phase 1: the LLM proposes current trends (Gemini free tier first).
Falls back to the notebook's static list when no LLM is configured or
every provider fails. A real search tool can be plugged in later.
"""

from __future__ import annotations

from typing import Any

from styla.agents.base import AgentBase
from styla.memory import SessionMemory
from styla.prompt_library import load_prompt
from styla.tools.llm import LLMClient

MOCK_TRENDS = ["pastels", "sneakercore", "oversized-blazers", "monochrome"]


class TrendAgent(AgentBase):
    def __init__(self, name: str, memory: SessionMemory, llm: LLMClient | None = None):
        super().__init__(name, memory)
        self.llm = llm

    def run(self, season: str = "the current season", **_: Any) -> dict[str, Any]:
        if self.llm and self.llm.providers:
            try:
                data = self.llm.complete_json(
                    f"Season: {season}. "
                    "Audience: a fashion app user who wants wearable, everyday styling.",
                    system=load_prompt("trend"),
                )
                trends = [str(t).strip() for t in data.get("trends", []) if str(t).strip()]
                if trends:
                    self.log("LLM trend analysis complete")
                    self.memory.trends = trends
                    return {"trends": trends, "notes": data.get("notes", ""), "source": "llm"}
            except Exception as exc:
                self.log(f"LLM trend analysis failed, using fallback: {exc}")
        self.log("Fetching latest fashion trends (mock)")
        self.memory.trends = list(MOCK_TRENDS)
        return {"trends": list(MOCK_TRENDS), "notes": "", "source": "mock"}
