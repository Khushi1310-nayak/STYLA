"""Tool implementations exposed through the MCP server.

Kept separate from the MCP wiring so they can be unit-tested without the
MCP runtime.
"""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from styla.agents.wardrobe_vision import WardrobeVisionAgent
from styla.config import get_env
from styla.image_validation import ImageValidationError, validate_image_bytes
from styla.media import LocalMediaStore, build_media_store
from styla.memory import SessionMemory
from styla.models import WardrobeItem
from styla.orchestrator import StylaOrchestrator
from styla.preferences import build_preference_context
from styla.storage import Storage
from styla.tools.llm import LLMClient
from styla.uploads import MAX_IMAGE_BYTES, MIME_BY_EXTENSION


class StylaTools:
    """Every STYLA capability, callable without the MCP runtime."""

    def __init__(self, storage: Storage, llm: LLMClient | None = None):
        self.storage = storage
        self.llm = llm

    # -- wardrobe --------------------------------------------------------

    def add_wardrobe_item(
        self,
        user_id: str,
        label: str,
        category: str,
        color: str,
        season_tags: list[str] | None = None,
        formality: int = 1,
        image_path: str | None = None,
    ) -> dict[str, Any]:
        item = self.storage.add_wardrobe_item(
            user_id,
            WardrobeItem(
                id="",
                label=label,
                category=category,
                color=color,
                season_tags=season_tags or ["all"],
                formality=min(5, max(1, formality)),
                image_path=image_path,
            ),
        )
        return asdict(item)

    def list_wardrobe(self, user_id: str) -> list[dict[str, Any]]:
        return [asdict(item) for item in self.storage.list_wardrobe(user_id)]

    def remove_wardrobe_item(self, user_id: str, item_id: str) -> dict[str, Any]:
        if self.storage.delete_wardrobe_item(user_id, item_id):
            return {"deleted": item_id}
        return {"error": f"Wardrobe item not found: {item_id}"}

    def scan_wardrobe_photo(
        self, user_id: str, image_path: str, uploads_dir: str | None = None
    ) -> dict[str, Any]:
        """Tag a clothing photo and store it; returns a draft to confirm."""
        path = Path(image_path)
        if not path.is_file():
            return {"error": f"Image not found: {image_path}"}
        mime_type = MIME_BY_EXTENSION.get(path.suffix.lower())
        if not mime_type:
            return {"error": f"Unsupported image type: {path.suffix}"}
        data = path.read_bytes()
        if len(data) > MAX_IMAGE_BYTES:
            return {"error": "Image too large (max 10 MB)"}

        try:
            mime_type = validate_image_bytes(data, mime_type)
        except ImageValidationError as exc:
            return {"error": str(exc)}

        profile = self.storage.get_or_create_user(user_id)
        store = (
            LocalMediaStore(Path(uploads_dir))
            if uploads_dir
            else build_media_store(Path(get_env("UPLOADS_DIR", "uploads")))
        )
        ref = store.save(data, mime_type)

        memory = SessionMemory()
        memory.register_profile(profile)
        agent = WardrobeVisionAgent("WardrobeVisionAgent", memory, llm=self.llm)
        try:
            draft = agent.run(data, mime_type=mime_type)
        except Exception as exc:
            store.delete(ref)
            return {"error": f"Vision tagging unavailable: {exc}"}
        return {**draft, "image_path": ref}

    # -- profile ---------------------------------------------------------

    def update_profile(
        self,
        user_id: str,
        preferred_colors: list[str] | None = None,
        disliked_items: list[str] | None = None,
        body_shape: str | None = None,
    ) -> dict[str, Any]:
        profile = self.storage.update_user_preferences(
            user_id,
            preferred_colors=preferred_colors,
            disliked_items=disliked_items,
            body_shape=body_shape,
        )
        return {
            "user_id": profile.user_id,
            "preferred_colors": profile.preferred_colors,
            "disliked_items": profile.disliked_items,
            "body_shape": profile.body_shape,
            "wardrobe_size": len(profile.wardrobe),
        }

    # -- styling & history ----------------------------------------------

    def style_outfit(
        self,
        user_id: str,
        event_type: str = "casual",
        temp_c: float = 22,
        location: str | None = None,
    ) -> dict[str, Any]:
        profile = self.storage.get_or_create_user(user_id)
        if not profile.wardrobe:
            return {"error": "Wardrobe is empty - add items with add_wardrobe_item first."}
        memory = SessionMemory()
        memory.register_profile(profile)
        preference_context = build_preference_context(
            self.storage.list_feedback(user_id, limit=20),
            self.storage.list_history(user_id, limit=10),
        )
        result = StylaOrchestrator(memory=memory, llm=self.llm).generate_outfits(
            user_id,
            event_type=event_type,
            temp_c=temp_c,
            location=location,
            preference_context=preference_context,
        )
        outfit_id = self.storage.save_outfit(
            user_id,
            event_type=event_type,
            temp_c=result["weather"]["temp_c"],
            candidates=result["final_recommendations"],
            evaluation=result["evaluation"],
        )
        return {"outfit_id": outfit_id, **result}

    def outfit_history(self, user_id: str, limit: int = 10) -> list[dict[str, Any]]:
        return self.storage.list_history(user_id, limit=limit)

    def rate_outfit(
        self, user_id: str, outfit_id: int, rating: int, comment: str = ""
    ) -> dict[str, Any]:
        if rating not in (-1, 1):
            return {"error": "rating must be 1 (like) or -1 (dislike)"}
        try:
            feedback_id = self.storage.save_feedback(user_id, outfit_id, rating, comment)
        except KeyError as exc:
            return {"error": str(exc)}
        return {"feedback_id": feedback_id}
