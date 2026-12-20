"""Event agent: turns an occasion into formality constraints."""

from __future__ import annotations

from typing import Any

from styla.agents.base import AgentBase

FORMALITY_BY_EVENT = {
    "casual": 1,
    "smart-casual": 2,
    "business": 3,
    "formal": 5,
    "date": 4,
    "party": 4,
}


class EventAgent(AgentBase):
    def run(self, event_type: str = "casual", dress_code: str | None = None, **_: Any) -> dict[str, Any]:
        self.log(f"Determining event constraints for: {event_type}/{dress_code}")
        return {
            "event_type": event_type,
            "dress_code": dress_code,
            "goal_formality": FORMALITY_BY_EVENT.get(event_type, 2),
        }
