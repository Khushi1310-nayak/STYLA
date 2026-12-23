"""Supabase storage backend (PostgREST over HTTPS).

Requires a Supabase project with the tables from ``supabase/schema.sql``
and ``SUPABASE_URL`` / ``SUPABASE_KEY`` (service role key) in the
environment. The SQLite backend is the default because it needs no setup.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

import requests

from styla.models import UserProfile, WardrobeItem

TIMEOUT = 30


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class SupabaseStorage:
    def __init__(self, url: str, api_key: str, timeout: int = TIMEOUT):
        self.base_url = url.rstrip("/") + "/rest/v1"
        self.api_key = api_key
        self.timeout = timeout

    # -- HTTP helpers ----------------------------------------------------

    def _headers(self, prefer: str | None = None) -> dict[str, str]:
        headers = {
            "apikey": self.api_key,
            "Authorization": f"Bearer {self.api_key}",
        }
        if prefer:
            headers["Prefer"] = prefer
        return headers

    def _get(self, table: str, params: dict[str, str]) -> list[dict[str, Any]]:
        response = requests.get(
            f"{self.base_url}/{table}",
            params=params,
            headers=self._headers(),
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def _post(self, table: str, payload: dict[str, Any] | list[dict[str, Any]]) -> list[dict[str, Any]]:
        response = requests.post(
            f"{self.base_url}/{table}",
            json=payload,
            headers=self._headers("return=representation"),
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    # -- users -----------------------------------------------------------

    def get_or_create_user(self, user_id: str) -> UserProfile:
        rows = self._get("users", {"user_id": f"eq.{user_id}", "select": "*"})
        if not rows:
            rows = self._post("users", {"user_id": user_id})
        user = rows[0]
        items = self._get(
            "wardrobe_items",
            {"user_id": f"eq.{user_id}", "select": "*", "order": "id.asc"},
        )
        return UserProfile(
            user_id=user["user_id"],
            preferred_colors=user.get("preferred_colors") or [],
            disliked_items=user.get("disliked_items") or [],
            body_shape=user.get("body_shape"),
            wardrobe=[self._item_from_row(item) for item in items],
        )

    def update_user_preferences(
        self,
        user_id: str,
        *,
        preferred_colors: list[str] | None = None,
        disliked_items: list[str] | None = None,
        body_shape: str | None = None,
    ) -> UserProfile:
        profile = self.get_or_create_user(user_id)
        payload: dict[str, Any] = {
            "preferred_colors": preferred_colors
            if preferred_colors is not None
            else profile.preferred_colors,
            "disliked_items": disliked_items
            if disliked_items is not None
            else profile.disliked_items,
            "body_shape": body_shape if body_shape is not None else profile.body_shape,
        }
        response = requests.patch(
            f"{self.base_url}/users",
            params={"user_id": f"eq.{user_id}"},
            json=payload,
            headers=self._headers("return=minimal"),
            timeout=self.timeout,
        )
        response.raise_for_status()
        return self.get_or_create_user(user_id)

    # -- wardrobe ----------------------------------------------------------

    def list_wardrobe(self, user_id: str) -> list[WardrobeItem]:
        rows = self._get(
            "wardrobe_items",
            {"user_id": f"eq.{user_id}", "select": "*", "order": "id.asc"},
        )
        return [self._item_from_row(row) for row in rows]

    def add_wardrobe_item(self, user_id: str, item: WardrobeItem) -> WardrobeItem:
        self.get_or_create_user(user_id)
        if not item.id:
            item.id = uuid.uuid4().hex[:8]
        self._post(
            "wardrobe_items",
            {
                "id": item.id,
                "user_id": user_id,
                "label": item.label,
                "category": item.category,
                "color": item.color,
                "season_tags": item.season_tags,
                "formality": item.formality,
                "image_path": item.image_path,
            },
        )
        return item

    def delete_wardrobe_item(self, user_id: str, item_id: str) -> bool:
        response = requests.delete(
            f"{self.base_url}/wardrobe_items",
            params={"user_id": f"eq.{user_id}", "id": f"eq.{item_id}"},
            headers=self._headers("return=representation"),
            timeout=self.timeout,
        )
        response.raise_for_status()
        return bool(response.json())

    # -- outfits & feedback -----------------------------------------------

    def save_outfit(
        self,
        user_id: str,
        *,
        event_type: str,
        temp_c: float,
        candidates: list[dict[str, Any]],
        evaluation: dict[str, Any],
    ) -> int:
        self.get_or_create_user(user_id)
        rows = self._post(
            "outfits",
            {
                "user_id": user_id,
                "created_at": _now(),
                "event_type": event_type,
                "temp_c": temp_c,
                "candidates": candidates,
                "evaluation": evaluation,
            },
        )
        return int(rows[0]["id"])

    def list_history(self, user_id: str, limit: int = 20) -> list[dict[str, Any]]:
        rows = self._get(
            "outfits",
            {
                "user_id": f"eq.{user_id}",
                "select": "*",
                "order": "id.desc",
                "limit": str(limit),
            },
        )
        return [
            {
                "outfit_id": row["id"],
                "event_type": row["event_type"],
                "temp_c": row["temp_c"],
                "created_at": row["created_at"],
                "candidates": row["candidates"],
                "evaluation": row["evaluation"],
            }
            for row in rows
        ]

    def save_feedback(
        self, user_id: str, outfit_id: int, rating: int, comment: str = ""
    ) -> int:
        exists = self._get(
            "outfits",
            {"id": f"eq.{outfit_id}", "user_id": f"eq.{user_id}", "select": "id"},
        )
        if not exists:
            raise KeyError(f"Outfit {outfit_id} not found for user {user_id}")
        rows = self._post(
            "feedback",
            {
                "user_id": user_id,
                "outfit_id": outfit_id,
                "rating": rating,
                "comment": comment,
                "created_at": _now(),
            },
        )
        return int(rows[0]["id"])

    def list_feedback(self, user_id: str, limit: int = 50) -> list[dict[str, Any]]:
        rows = self._get(
            "feedback",
            {
                "user_id": f"eq.{user_id}",
                "select": "*",
                "order": "id.desc",
                "limit": str(limit),
            },
        )
        if not rows:
            return []
        outfit_ids = sorted({int(row["outfit_id"]) for row in rows})
        outfits = self._get(
            "outfits",
            {
                "id": f"in.({','.join(str(i) for i in outfit_ids)})",
                "select": "id,candidates",
            },
        )
        looks_by_outfit = {
            int(outfit["id"]): [c.get("desc", "") for c in (outfit.get("candidates") or [])]
            for outfit in outfits
        }
        return [
            {
                "feedback_id": row["id"],
                "outfit_id": int(row["outfit_id"]),
                "rating": row["rating"],
                "comment": row.get("comment", ""),
                "created_at": row.get("created_at"),
                "looks": looks_by_outfit.get(int(row["outfit_id"]), []),
            }
            for row in rows
        ]

    # -- helpers -----------------------------------------------------------

    @staticmethod
    def _item_from_row(row: dict[str, Any]) -> WardrobeItem:
        return WardrobeItem(
            id=row["id"],
            label=row["label"],
            category=row["category"],
            color=row["color"],
            season_tags=row.get("season_tags") or [],
            formality=row.get("formality", 1),
            image_path=row.get("image_path"),
        )

    # -- API keys ------------------------------------------------------------

    def create_api_key(self, name: str, key_hash: str, prefix: str) -> dict[str, Any]:
        rows = self._post(
            "api_keys",
            {
                "name": name,
                "key_hash": key_hash,
                "prefix": prefix,
                "created_at": _now(),
            },
        )
        row = rows[0]
        return {
            "id": row["id"],
            "name": row["name"],
            "prefix": row["prefix"],
            "created_at": row["created_at"],
            "last_used_at": row.get("last_used_at"),
            "revoked_at": row.get("revoked_at"),
        }

    def list_api_keys(self) -> list[dict[str, Any]]:
        return self._get(
            "api_keys",
            {
                "select": "id,name,prefix,created_at,last_used_at,revoked_at",
                "order": "created_at.desc",
            },
        )

    def find_api_key(self, key_hash: str) -> dict[str, Any] | None:
        rows = self._get(
            "api_keys",
            {
                "key_hash": f"eq.{key_hash}",
                "revoked_at": "is.null",
                "select": "id,name,prefix",
            },
        )
        return rows[0] if rows else None

    def touch_api_key(self, key_id: str) -> None:
        response = requests.patch(
            f"{self.base_url}/api_keys",
            params={"id": f"eq.{key_id}"},
            json={"last_used_at": _now()},
            headers=self._headers("return=minimal"),
            timeout=self.timeout,
        )
        response.raise_for_status()

    def revoke_api_key(self, key_id: str) -> bool:
        response = requests.patch(
            f"{self.base_url}/api_keys",
            params={"id": f"eq.{key_id}", "revoked_at": "is.null"},
            json={"revoked_at": _now()},
            headers=self._headers("return=representation"),
            timeout=self.timeout,
        )
        response.raise_for_status()
        return bool(response.json())
