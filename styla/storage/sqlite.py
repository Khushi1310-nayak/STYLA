"""SQLite storage backend - the zero-config default."""

from __future__ import annotations

import json
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from styla.models import UserProfile, WardrobeItem

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id TEXT PRIMARY KEY,
    preferred_colors TEXT NOT NULL DEFAULT '[]',
    disliked_items TEXT NOT NULL DEFAULT '[]',
    body_shape TEXT
);

CREATE TABLE IF NOT EXISTS wardrobe_items (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    label TEXT NOT NULL,
    category TEXT NOT NULL,
    color TEXT NOT NULL,
    season_tags TEXT NOT NULL DEFAULT '[]',
    formality INTEGER NOT NULL DEFAULT 1,
    image_path TEXT
);

CREATE TABLE IF NOT EXISTS outfits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    created_at TEXT NOT NULL,
    event_type TEXT NOT NULL,
    temp_c REAL,
    candidates TEXT NOT NULL,
    evaluation TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    outfit_id INTEGER NOT NULL REFERENCES outfits(id) ON DELETE CASCADE,
    rating INTEGER NOT NULL,
    comment TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS api_keys (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    key_hash TEXT NOT NULL UNIQUE,
    prefix TEXT NOT NULL,
    user_id TEXT,
    created_at TEXT NOT NULL,
    last_used_at TEXT
);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class SQLiteStorage:
    """Single-file storage, safe for FastAPI's thread pool."""

    def __init__(self, path: str | Path = "styla.db"):
        self.path = str(path)
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._lock = threading.Lock()
        with self._lock:
            self._conn.executescript(SCHEMA)
            columns = {
                row[1] for row in self._conn.execute("PRAGMA table_info(api_keys)")
            }
            if "user_id" not in columns:
                self._conn.execute("ALTER TABLE api_keys ADD COLUMN user_id TEXT")
            self._conn.commit()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    # -- users ---------------------------------------------------------

    def get_or_create_user(self, user_id: str) -> UserProfile:
        with self._lock:
            self._conn.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
            self._conn.commit()
            row = self._conn.execute(
                "SELECT * FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            items = self._conn.execute(
                "SELECT * FROM wardrobe_items WHERE user_id = ? ORDER BY rowid", (user_id,)
            ).fetchall()
        return UserProfile(
            user_id=row["user_id"],
            preferred_colors=json.loads(row["preferred_colors"]),
            disliked_items=json.loads(row["disliked_items"]),
            body_shape=row["body_shape"],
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
        with self._lock:
            self._conn.execute(
                "UPDATE users SET preferred_colors = ?, disliked_items = ?, body_shape = ? WHERE user_id = ?",
                (
                    json.dumps(preferred_colors if preferred_colors is not None else profile.preferred_colors),
                    json.dumps(disliked_items if disliked_items is not None else profile.disliked_items),
                    body_shape if body_shape is not None else profile.body_shape,
                    user_id,
                ),
            )
            self._conn.commit()
        return self.get_or_create_user(user_id)

    # -- wardrobe --------------------------------------------------------

    def list_wardrobe(self, user_id: str) -> list[WardrobeItem]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM wardrobe_items WHERE user_id = ? ORDER BY rowid", (user_id,)
            ).fetchall()
        return [self._item_from_row(row) for row in rows]

    def add_wardrobe_item(self, user_id: str, item: WardrobeItem) -> WardrobeItem:
        self.get_or_create_user(user_id)
        if not item.id:
            item.id = uuid.uuid4().hex[:8]
        with self._lock:
            self._conn.execute(
                "INSERT INTO wardrobe_items (id, user_id, label, category, color, season_tags, formality, image_path) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    item.id,
                    user_id,
                    item.label,
                    item.category,
                    item.color,
                    json.dumps(item.season_tags),
                    item.formality,
                    item.image_path,
                ),
            )
            self._conn.commit()
        return item

    def delete_wardrobe_item(self, user_id: str, item_id: str) -> bool:
        with self._lock:
            cursor = self._conn.execute(
                "DELETE FROM wardrobe_items WHERE user_id = ? AND id = ?", (user_id, item_id)
            )
            self._conn.commit()
        return cursor.rowcount > 0

    # -- outfits & feedback ----------------------------------------------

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
        with self._lock:
            cursor = self._conn.execute(
                "INSERT INTO outfits (user_id, created_at, event_type, temp_c, candidates, evaluation) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    user_id,
                    _now(),
                    event_type,
                    temp_c,
                    json.dumps(candidates),
                    json.dumps(evaluation),
                ),
            )
            self._conn.commit()
            return int(cursor.lastrowid)

    def list_history(self, user_id: str, limit: int = 20) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM outfits WHERE user_id = ? ORDER BY id DESC LIMIT ?",
                (user_id, limit),
            ).fetchall()
        return [
            {
                "outfit_id": row["id"],
                "event_type": row["event_type"],
                "temp_c": row["temp_c"],
                "created_at": row["created_at"],
                "candidates": json.loads(row["candidates"]),
                "evaluation": json.loads(row["evaluation"]),
            }
            for row in rows
        ]

    def save_feedback(
        self, user_id: str, outfit_id: int, rating: int, comment: str = ""
    ) -> int:
        with self._lock:
            exists = self._conn.execute(
                "SELECT 1 FROM outfits WHERE id = ? AND user_id = ?", (outfit_id, user_id)
            ).fetchone()
            if not exists:
                raise KeyError(f"Outfit {outfit_id} not found for user {user_id}")
            cursor = self._conn.execute(
                "INSERT INTO feedback (user_id, outfit_id, rating, comment, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (user_id, outfit_id, rating, comment, _now()),
            )
            self._conn.commit()
            return int(cursor.lastrowid)

    def list_feedback(self, user_id: str, limit: int = 50) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT f.id, f.outfit_id, f.rating, f.comment, f.created_at, o.candidates "
                "FROM feedback f JOIN outfits o ON o.id = f.outfit_id "
                "WHERE f.user_id = ? ORDER BY f.id DESC LIMIT ?",
                (user_id, limit),
            ).fetchall()
        return [
            {
                "feedback_id": row["id"],
                "outfit_id": row["outfit_id"],
                "rating": row["rating"],
                "comment": row["comment"],
                "created_at": row["created_at"],
                "looks": [c.get("desc", "") for c in json.loads(row["candidates"])],
            }
            for row in rows
        ]

    # -- helpers ---------------------------------------------------------

    @staticmethod
    def _item_from_row(row: sqlite3.Row) -> WardrobeItem:
        return WardrobeItem(
            id=row["id"],
            label=row["label"],
            category=row["category"],
            color=row["color"],
            season_tags=json.loads(row["season_tags"]),
            formality=row["formality"],
            image_path=row["image_path"],
        )

    # -- API keys --------------------------------------------------------

    def create_api_key(
        self, name: str, key_hash: str, prefix: str, user_id: str | None = None
    ) -> dict[str, Any]:
        key_id = uuid.uuid4().hex
        created_at = _now()
        with self._lock:
            self._conn.execute(
                "INSERT INTO api_keys (id, name, key_hash, prefix, user_id, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (key_id, name, key_hash, prefix, user_id, created_at),
            )
            self._conn.commit()
        return {
            "id": key_id,
            "name": name,
            "prefix": prefix,
            "user_id": user_id,
            "created_at": created_at,
            "last_used_at": None,
        }

    def list_api_keys(self) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT id, name, prefix, user_id, created_at, last_used_at "
                "FROM api_keys ORDER BY created_at DESC"
            ).fetchall()
        return [dict(row) for row in rows]

    def find_api_key(self, key_hash: str) -> dict[str, Any] | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT id, name, prefix, user_id FROM api_keys WHERE key_hash = ?",
                (key_hash,),
            ).fetchone()
        return dict(row) if row else None

    def touch_api_key(self, key_id: str) -> None:
        with self._lock:
            self._conn.execute(
                "UPDATE api_keys SET last_used_at = ? WHERE id = ?", (_now(), key_id)
            )
            self._conn.commit()

    def delete_api_key(self, key_id: str) -> bool:
        with self._lock:
            cursor = self._conn.execute("DELETE FROM api_keys WHERE id = ?", (key_id,))
            self._conn.commit()
        return cursor.rowcount > 0
