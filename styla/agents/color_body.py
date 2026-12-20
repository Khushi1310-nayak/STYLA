"""Color & body shape agent.

Phase 1: LLM palette analysis with a deterministic fallback.
"""

from __future__ import annotations

from typing import Any

from styla.agents.base import AgentBase
from styla.memory import SessionMemory
from styla.models import UserProfile
from styla.prompt_library import load_prompt
from styla.tools.llm import LLMClient


class ColorBodyAgent(AgentBase):
    def __init__(self, name: str, memory: SessionMemory, llm: LLMClient | None = None):
        super().__init__(name, memory)
        self.llm = llm

    def run(self, user_profile: UserProfile, occasion: str = "everyday", **_: Any) -> dict[str, Any]:
        if self.llm and self.llm.providers:
            try:
                data = self.llm.complete_json(
                    "User preferences:\n"
                    f"- Preferred colors: {', '.join(user_profile.preferred_colors) or 'unknown'}\n"
                    f"- Body shape: {user_profile.body_shape or 'unknown'}\n"
                    f"- Occasion: {occasion}\n",
                    system=load_prompt("color_body"),
                )
                palette = [str(c).strip() for c in data.get("palette", []) if str(c).strip()]
                if palette:
                    self.log("LLM color analysis complete")
                    return {
                        "colors": palette,
                        "body_shape": user_profile.body_shape,
                        "avoid": data.get("avoid", []),
                        "silhouette_notes": data.get("silhouette_notes", ""),
                        "source": "llm",
                    }
            except Exception as exc:
                self.log(f"LLM color analysis failed, using fallback: {exc}")

        self.log("Analyzing color palette and body shape")
        return {
            "colors": user_profile.preferred_colors + ["beige"],
            "body_shape": user_profile.body_shape,
            "avoid": [],
            "silhouette_notes": "",
            "source": "heuristic",
        }
