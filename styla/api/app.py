"""FastAPI application for STYLA."""

from __future__ import annotations

import hashlib
import logging
import secrets
from dataclasses import asdict
from pathlib import Path
from typing import Any

from fastapi import (
    APIRouter,
    Depends,
    FastAPI,
    File,
    HTTPException,
    Query,
    Request,
    Security,
    UploadFile,
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from fastapi.staticfiles import StaticFiles

from styla.agents.wardrobe_vision import WardrobeVisionAgent
from styla.api.schemas import (
    ApiKeyIn,
    FeedbackIn,
    ProfileOut,
    ProfileUpdate,
    StylizeRequest,
    WardrobeItemIn,
    WardrobeItemOut,
    WardrobeScanOut,
)
from styla.config import get_env, load_env
from styla.memory import SessionMemory
from styla.models import WardrobeItem
from styla.orchestrator import StylaOrchestrator
from styla.preferences import build_preference_context
from styla.storage import Storage, build_storage
from styla.tools.llm import LLMClient
from styla.uploads import MAX_IMAGE_BYTES, save_upload

logger = logging.getLogger("STYLA.api")

DEFAULT_CORS_ORIGINS = "http://localhost:3000,http://127.0.0.1:3000"

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def _hash_key(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def create_app(
    storage: Storage | None = None,
    llm: LLMClient | None = None,
    api_key: str | None = None,
    cors_origins: list[str] | None = None,
    uploads_dir: str | Path | None = None,
) -> FastAPI:
    """Build the app. Dependencies are injectable for tests."""
    expected_key = api_key or get_env("STYLA_API_KEY")
    if not expected_key:
        raise RuntimeError(
            "STYLA_API_KEY is not set - refusing to start an unauthenticated API. "
            'Generate one with: python -c "import secrets; print(secrets.token_urlsafe(32))"'
        )
    origins = cors_origins or [
        origin.strip()
        for origin in (get_env("CORS_ORIGINS") or DEFAULT_CORS_ORIGINS).split(",")
        if origin.strip()
    ]

    app = FastAPI(
        title="STYLA API",
        version="0.2.0",
        description="Multi-agent AI fashion stylist - REST backend.",
    )
    app.state.storage = storage or build_storage()
    app.state.llm = llm

    uploads_path = Path(uploads_dir or get_env("UPLOADS_DIR", "uploads"))
    uploads_path.mkdir(parents=True, exist_ok=True)
    app.state.uploads_dir = uploads_path
    app.mount("/media", StaticFiles(directory=uploads_path), name="media")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    def require_api_key(
        request: Request, key: str | None = Security(api_key_header)
    ) -> None:
        """Accept the master key or any active generated key."""
        if key is None:
            raise HTTPException(
                status_code=401, detail="Missing API key (send it as X-API-Key)"
            )
        if secrets.compare_digest(key, expected_key):
            return
        stored = request.app.state.storage.find_api_key(_hash_key(key))
        if stored is None:
            raise HTTPException(status_code=401, detail="Invalid or revoked API key")
        request.app.state.storage.touch_api_key(stored["id"])

    def require_master_key(key: str | None = Security(api_key_header)) -> None:
        """Key management is reserved for the master key."""
        if key is None or not secrets.compare_digest(key, expected_key):
            raise HTTPException(status_code=401, detail="Master API key required")

    protected = APIRouter(dependencies=[Depends(require_api_key)])
    admin = APIRouter(dependencies=[Depends(require_master_key)])

    @app.get("/health")
    def health(request: Request) -> dict[str, Any]:
        llm_client = request.app.state.llm
        return {
            "status": "ok",
            "storage": type(request.app.state.storage).__name__,
            "llm_providers": llm_client.provider_names if llm_client else [],
        }

    # -- wardrobe ------------------------------------------------------

    @protected.get("/users/{user_id}/wardrobe", response_model=list[WardrobeItemOut])
    def list_wardrobe(user_id: str, request: Request) -> list[dict[str, Any]]:
        items = request.app.state.storage.list_wardrobe(user_id)
        return [asdict(item) for item in items]

    @protected.post(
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

    @protected.delete("/users/{user_id}/wardrobe/{item_id}", status_code=204)
    def delete_wardrobe_item(user_id: str, item_id: str, request: Request) -> None:
        if not request.app.state.storage.delete_wardrobe_item(user_id, item_id):
            raise HTTPException(status_code=404, detail="Wardrobe item not found")

    @protected.post("/users/{user_id}/wardrobe/scan", response_model=WardrobeScanOut)
    async def scan_wardrobe_item(
        user_id: str, request: Request, file: UploadFile = File(...)
    ) -> dict[str, Any]:
        """Tag a clothing photo with the vision model.

        Returns a draft (plus the stored image name) - the user confirms it
        with POST /users/{user_id}/wardrobe.
        """
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=415, detail="Upload an image file (jpeg/png/webp/gif)"
            )
        data = await file.read()
        if not data:
            raise HTTPException(status_code=400, detail="Empty file")
        if len(data) > MAX_IMAGE_BYTES:
            raise HTTPException(status_code=413, detail="Image too large (max 10 MB)")

        profile = request.app.state.storage.get_or_create_user(user_id)
        filename = save_upload(data, file.content_type, request.app.state.uploads_dir)
        memory = SessionMemory()
        memory.register_profile(profile)
        agent = WardrobeVisionAgent(
            "WardrobeVisionAgent", memory, llm=request.app.state.llm
        )
        try:
            draft = agent.run(data, mime_type=file.content_type)
        except Exception as exc:
            (request.app.state.uploads_dir / filename).unlink(missing_ok=True)
            raise HTTPException(
                status_code=503, detail=f"Vision tagging unavailable: {exc}"
            ) from exc
        return {**draft, "image_path": filename}

    # -- profile -------------------------------------------------------

    @protected.get("/users/{user_id}/profile", response_model=ProfileOut)
    def get_profile(user_id: str, request: Request) -> ProfileOut:
        profile = request.app.state.storage.get_or_create_user(user_id)
        return ProfileOut(
            user_id=profile.user_id,
            preferred_colors=profile.preferred_colors,
            disliked_items=profile.disliked_items,
            body_shape=profile.body_shape,
            wardrobe_size=len(profile.wardrobe),
        )

    @protected.put("/users/{user_id}/profile", response_model=ProfileOut)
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

    @protected.post("/stylize")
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
        preference_context = build_preference_context(
            storage.list_feedback(payload.user_id, limit=20),
            storage.list_history(payload.user_id, limit=10),
        )
        result = orchestrator.generate_outfits(
            payload.user_id,
            event_type=payload.event_type,
            temp_c=payload.temp_c,
            location=payload.location,
            preference_context=preference_context,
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

    @protected.get("/users/{user_id}/history")
    def history(
        user_id: str, request: Request, limit: int = Query(20, ge=1, le=100)
    ) -> list[dict[str, Any]]:
        return request.app.state.storage.list_history(user_id, limit=limit)

    @protected.post("/feedback", status_code=201)
    def feedback(payload: FeedbackIn, request: Request) -> dict[str, int]:
        try:
            feedback_id = request.app.state.storage.save_feedback(
                payload.user_id, payload.outfit_id, payload.rating, payload.comment
            )
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return {"feedback_id": feedback_id}

    # -- API keys (master key only) -------------------------------------

    @admin.post("/keys", status_code=201)
    def create_key(payload: ApiKeyIn, request: Request) -> dict[str, Any]:
        raw_key = "sty_" + secrets.token_urlsafe(32)
        record = request.app.state.storage.create_api_key(
            name=payload.name,
            key_hash=_hash_key(raw_key),
            prefix=raw_key[:12],
        )
        # The plaintext key is returned exactly once - it is never stored.
        return {**record, "key": raw_key}

    @admin.get("/keys")
    def list_keys(request: Request) -> list[dict[str, Any]]:
        return request.app.state.storage.list_api_keys()

    @admin.delete("/keys/{key_id}", status_code=204)
    def revoke_key(key_id: str, request: Request) -> None:
        if not request.app.state.storage.delete_api_key(key_id):
            raise HTTPException(status_code=404, detail="API key not found")

    app.include_router(protected)
    app.include_router(admin)
    return app


def build_default_app() -> FastAPI:
    """App factory used by ``run_api.py`` and ``uvicorn --factory``."""
    load_env()
    llm = LLMClient.from_env()
    return create_app(storage=build_storage(), llm=llm)
