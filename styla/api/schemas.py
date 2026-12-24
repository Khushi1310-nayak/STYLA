"""Pydantic request/response models for the STYLA API."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Category = Literal["top", "bottom", "outer", "onepiece", "shoes", "accessory"]


class WardrobeItemIn(BaseModel):
    id: str | None = None
    label: str = Field(min_length=1, max_length=120)
    category: Category
    color: str = Field(min_length=1, max_length=50)
    season_tags: list[str] = Field(default_factory=list)
    formality: int = Field(1, ge=1, le=5)
    image_path: str | None = None


class WardrobeItemOut(WardrobeItemIn):
    id: str


class WardrobeScanOut(BaseModel):
    label: str
    category: Category
    color: str
    season_tags: list[str]
    formality: int
    confidence: float
    image_path: str


class ProfileUpdate(BaseModel):
    preferred_colors: list[str] | None = None
    disliked_items: list[str] | None = None
    body_shape: str | None = None


class ProfileOut(BaseModel):
    user_id: str
    preferred_colors: list[str]
    disliked_items: list[str]
    body_shape: str | None
    wardrobe_size: int


class StylizeRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    event_type: str = "casual"
    temp_c: float = 22
    location: str | None = None


class FeedbackIn(BaseModel):
    user_id: str
    outfit_id: int
    rating: Literal[-1, 1]
    comment: str = ""


class ApiKeyIn(BaseModel):
    name: str = Field("playground", min_length=1, max_length=80)
    user_id: str | None = Field(
        None,
        max_length=100,
        description="Optional owner binding: this key can only access that user's data",
    )
