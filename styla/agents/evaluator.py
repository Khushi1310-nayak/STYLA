"""Evaluation agent: ranks the final candidates and explains the winner.

Phase 1: LLM-as-judge with a deterministic fallback (heuristic score order).
"""

from __future__ import annotations

from typing import Any

from styla.agents.base import AgentBase
from styla.memory import SessionMemory
from styla.prompt_library import load_prompt
from styla.tools.llm import LLMClient


class EvaluationAgent(AgentBase):
    def __init__(self, name: str, memory: SessionMemory, llm: LLMClient | None = None):
        super().__init__(name, memory)
        self.llm = llm

    def _heuristic(self, candidates: list[dict[str, Any]]) -> dict[str, Any]:
        ranked = [
            {
                "desc": c.get("desc", ""),
                "score": c.get("score", 0),
                "verdict": "keep",
                "rationale": "Heuristic ranking (no LLM evaluation).",
            }
            for c in candidates
        ]
        return {
            "ranked": ranked,
            "winner": ranked[0]["desc"] if ranked else None,
            "confidence": 0.5 if ranked else 0.0,
            "source": "heuristic",
        }

    def run(
        self,
        candidates: list[dict[str, Any]],
        *,
        event_type: str = "casual",
        weather: dict[str, Any] | None = None,
        trends: dict[str, Any] | None = None,
        preference_context: str = "",
        **_: Any,
    ) -> dict[str, Any]:
        if self.llm and self.llm.providers and candidates:
            temp = (weather or {}).get("temp_c", "unknown")
            trend_list = ", ".join((trends or {}).get("trends", []))
            context = (
                f"Event: {event_type}\nWeather: {temp}C\nTrends: {trend_list}\n\nOutfits:\n"
                + "\n".join(
                    f"- {c['desc']} (heuristic score {c.get('score')}, "
                    f"accessory: {c.get('accessory_suggestion', 'none')})"
                    for c in candidates
                )
            )
            if preference_context:
                context = f"User preferences:\n{preference_context}\n\n{context}"
            try:
                data = self.llm.complete_json(context, system=load_prompt("evaluator"))
                ranked = [r for r in data.get("ranked", []) if isinstance(r, dict)]
                if ranked:
                    self.log("LLM evaluation complete")
                    return {
                        "ranked": ranked,
                        "winner": data.get("winner") or ranked[0].get("desc"),
                        "confidence": data.get("confidence", 0.8),
                        "source": "llm",
                    }
            except Exception as exc:
                self.log(f"LLM evaluation failed, using heuristic: {exc}")

        self.log("Evaluating recommendations (heuristic)")
        return self._heuristic(candidates)
