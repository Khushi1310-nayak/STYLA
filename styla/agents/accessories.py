"""Accessories agent.

Phase 1: LLM stylist that completes each outfit with accessories, shoes,
makeup and hair. Falls back to the notebook's simple rule.
"""

from __future__ import annotations

from typing import Any

from styla.agents.base import AgentBase
from styla.memory import SessionMemory
from styla.prompt_library import load_prompt
from styla.tools.llm import LLMClient


class AccessoriesAgent(AgentBase):
    def __init__(self, name: str, memory: SessionMemory, llm: LLMClient | None = None):
        super().__init__(name, memory)
        self.llm = llm

    def _fallback(self, candidate: dict[str, Any]) -> dict[str, Any]:
        desc = candidate.get("desc", "")
        pick = "Minimal necklace" if "dress" in desc.lower() else "Simple watch"
        return {**candidate, "accessory_suggestion": pick, "makeup": "", "hair": "", "rationale": ""}

    def run(
        self, candidate_descs: list[dict[str, Any]], event_type: str = "casual", **_: Any
    ) -> dict[str, Any]:
        if self.llm and self.llm.providers and candidate_descs:
            try:
                data = self.llm.complete_json(
                    f"Event: {event_type}\nOutfits:\n"
                    + "\n".join(f"- {c['desc']}" for c in candidate_descs),
                    system=load_prompt("accessories"),
                )
                suggestions = {
                    str(s.get("desc", "")): s
                    for s in data.get("enhanced", [])
                    if isinstance(s, dict)
                }
                enhanced = []
                for candidate in candidate_descs:
                    suggestion = suggestions.get(candidate["desc"])
                    if suggestion and suggestion.get("accessory_suggestion"):
                        enhanced.append(
                            {
                                **candidate,
                                "accessory_suggestion": suggestion["accessory_suggestion"],
                                "makeup": suggestion.get("makeup", ""),
                                "hair": suggestion.get("hair", ""),
                                "rationale": suggestion.get("rationale", ""),
                            }
                        )
                    else:
                        enhanced.append(self._fallback(candidate))
                self.log("LLM accessory styling complete")
                return {"enhanced_candidates": enhanced, "source": "llm"}
            except Exception as exc:
                self.log(f"LLM accessory styling failed, using fallback: {exc}")

        self.log("Adding accessory suggestions (mock)")
        return {
            "enhanced_candidates": [self._fallback(c) for c in candidate_descs],
            "source": "heuristic",
        }
