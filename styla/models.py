"""Core data models shared by every STYLA agent."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class WardrobeItem:
    """A single piece of clothing or accessory."""

    id: str
    label: str
    category: str  # top | bottom | outer | onepiece | shoes | accessory
    color: str
    season_tags: list[str] = field(default_factory=list)
    formality: int = 1  # 1 = casual ... 5 = formal
    image_path: Optional[str] = None


@dataclass
class UserProfile:
    """Everything STYLA remembers about one user."""

    user_id: str
    preferred_colors: list[str] = field(default_factory=list)
    disliked_items: list[str] = field(default_factory=list)
    body_shape: Optional[str] = None
    wardrobe: list[WardrobeItem] = field(default_factory=list)
    past_outfits: list[dict[str, Any]] = field(default_factory=list)
