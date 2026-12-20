"""FastAPI application for STYLA."""

from __future__ import annotations

import logging
from dataclasses import asdict
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware

from styla.api.schemas import (
    FeedbackIn,
    ProfileOut,
    ProfileUpdate,
    StylizeRequest,
    WardrobeItemIn,
    WardrobeItemOut,
)
from styla.config import load_env
from styla.memory import SessionMemory
from styla.models import WardrobeItem
from styla.orchestrator import StylaOrchestrator
from styla.storage import Storage, build_storage
from styla.tools.llm import LLMClient

logger = logging.getLogger("STYLA.api")


def create_app(storage: Storage | None = None, llm: LLMClient | None = None) -> FastAPI:
    """Build the app. Dependencies are injectable for tests."""
    app = FastAPI(
        title="STYLA API",
        version="0.2.0",
        description="Multi-agent AI fashion stylist - REST backend.",
    )
    app.state.storage = storage or build_storage()
    app.state.llm = llm

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # dev-friendly; tighten before deploying publicly
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health(request: Request) -> dict[str, Any]:
        llm_client = request.app.state.llm
        return {
            "status": "ok",
            "storage": type(request.app.state.storage).__name__,
            "llm_providers": llm_client.provider_names if llm_client else [],
        }

    # -- wardrobe ------------------------------------------------------

    @app.get("/users/{user_id}/wardrobe", response_model=list[WardrobeItemOut])
    def list_wardrobe(user_id: str, request: Request) -> list[dict[str, Any]]:
        items = request.app.state.storage.list_wardrobe(user_id)
        return [asdict(item) for item in items]

    @app.post(
        "/users/{user_id}/wardrobe",
        response_model=WardrobeItemOut,
        status_code=201,
    )
    def add_wardrobe_item(
        user_id: str, item: WardrobeItemIn, request: Request
    ) -> dict[str, Any]:
        stored = request.app.state.storage.add_wardrobe_item(
            user_id,
            WardrobeItem(
                id=item.id or "",
                label=item.label,
                category=item.category,
                color=item.color,
                season_tags=item.season_tags,
                formality=item.formality,
                image_path=item.image_path,
            ),
        )
        return asdict(stored)

    @app.delete("/users/{user_id}/wardrobe/{item_id}", status_code=204)
    def delete_wardrobe_item(user_id: str, item_id: str, request: Request) -> None:
        if not request.app.state.storage.delete_wardrobe_item(user_id, item_id):
            raise HTTPException(status_code=404, detail="Wardrobe item not found")

    # -- profile -------------------------------------------------------

    @app.put("/users/{user_id}/profile", response_model=ProfileOut)
    def update_profile(
        user_id: str, update: ProfileUpdate, request: Request
    ) -> ProfileOut:
        profile = request.app.state.storage.update_user_preferences(
            user_id,
            preferred_colors=update.preferred_colors,
            disliked_items=update.disliked_items,
            body_shape=update.body_shape,
        )
        return ProfileOut(
            user_id=profile.user_id,
            preferred_colors=profile.preferred_colors,
            disliked_items=profile.disliked_items,
            body_shape=profile.body_shape,
            wardrobe_size=len(profile.wardrobe),
        )

    # -- styling -------------------------------------------------------

    @app.post("/stylize")
    def stylize(payload: StylizeRequest, request: Request) -> dict[str, Any]:
        storage = request.app.state.storage
        profile = storage.get_or_create_user(payload.user_id)
        if not profile.wardrobe:
            raise HTTPException(
                status_code=400,
                detail="Wardrobe is empty - add items with POST /users/{user_id}/wardrobe first",
            )
        memory = SessionMemory()
        memory.register_profile(profile)
        orchestrator = StylaOrchestrator(memory=memory, llm=request.app.state.llm)
        result = orchestrator.generate_outfits(
            payload.user_id,
            event_type=payload.event_type,
            temp_c=payload.temp_c,
            location=payload.location,
        )
        outfit_id = storage.save_outfit(
            payload.user_id,
            event_type=payload.event_type,
            temp_c=result["weather"]["temp_c"],
            candidates=result["final_recommendations"],
            evaluation=result["evaluation"],
        )
        return {**result, "outfit_id": outfit_id}

    # -- history & feedback ---------------------------------------------

    @app.get("/users/{user_id}/history")
    def history(
        user_id: str, request: Request, limit: int = Query(20, ge=1, le=100)
    ) -> list[dict[str, Any]]:
        return request.app.state.storage.list_history(user_id, limit=limit)

    @app.post("/feedback", status_code=201)
    def feedback(payload: FeedbackIn, request: Request) -> dict[str, int]:
        try:
            feedback_id = request.app.state.storage.save_feedback(
                payload.user_id, payload.outfit_id, payload.rating, payload.comment
            )
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return {"feedback_id": feedback_id}

    return app


def build_default_app() -> FastAPI:
    """App factory used by ``run_api.py`` and ``uvicorn --factory``."""
    load_env()
    llm = LLMClient.from_env()
    return create_app(storage=build_storage(), llm=llm)
