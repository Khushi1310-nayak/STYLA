"""Base class for every STYLA agent."""

from __future__ import annotations

import logging
from typing import Any

from styla.memory import SessionMemory

logger = logging.getLogger("STYLA")


class AgentBase:
    """Common plumbing: a name, shared memory and consistent logging."""

    def __init__(self, name: str, memory: SessionMemory):
        self.name = name
        self.memory = memory

    def log(self, message: str) -> None:
        logger.info("[%s] %s", self.name, message)

    def run(self, **kwargs: Any) -> dict[str, Any]:
        raise NotImplementedError(f"{type(self).__name__} must implement run()")
