"""Wardrobe image storage.

LocalMediaStore writes to a directory served at /media. SupabaseMediaStore
uploads to the `wardrobe` Storage bucket (created on first use) and returns
the public URL - durable across restarts and deploys.
"""

from __future__ import annotations

import logging
import uuid
from pathlib import Path
from typing import Protocol, runtime_checkable

import requests

from styla.config import get_env
from styla.uploads import EXTENSIONS

logger = logging.getLogger("STYLA.media")

BUCKET = "wardrobe"
TIMEOUT = 30


def _new_filename(content_type: str) -> str:
    return f"{uuid.uuid4().hex}{EXTENSIONS.get(content_type, '.bin')}"


@runtime_checkable
class MediaStore(Protocol):
    def save(self, data: bytes, content_type: str) -> str:
        """Store bytes and return the reference persisted on the item."""
        ...

    def delete(self, ref: str) -> None:
        """Best-effort removal of a stored reference."""
        ...


class LocalMediaStore:
    def __init__(self, directory: str | Path):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    def save(self, data: bytes, content_type: str) -> str:
        filename = _new_filename(content_type)
        (self.directory / filename).write_bytes(data)
        return filename

    def delete(self, ref: str) -> None:
        (self.directory / Path(ref).name).unlink(missing_ok=True)


class SupabaseMediaStore:
    def __init__(self, url: str, api_key: str, bucket: str = BUCKET):
        self.base_url = url.rstrip("/")
        self.api_key = api_key
        self.bucket = bucket
        self._ensured = False

    def _headers(self, content_type: str | None = None) -> dict[str, str]:
        headers = {"apikey": self.api_key, "Authorization": f"Bearer {self.api_key}"}
        if content_type:
            headers["Content-Type"] = content_type
        return headers

    def ensure_bucket(self) -> None:
        if self._ensured:
            return
        self._ensured = True
        try:
            response = requests.post(
                f"{self.base_url}/storage/v1/bucket",
                json={"id": self.bucket, "name": self.bucket, "public": True},
                headers=self._headers(),
                timeout=TIMEOUT,
            )
            if response.status_code >= 400 and "already exists" not in response.text.lower():
                logger.warning("Bucket ensure returned %s", response.status_code)
        except requests.RequestException as exc:
            logger.warning("Could not ensure storage bucket: %s", exc)

    def save(self, data: bytes, content_type: str) -> str:
        self.ensure_bucket()
        filename = _new_filename(content_type)
        response = requests.post(
            f"{self.base_url}/storage/v1/object/{self.bucket}/{filename}",
            data=data,
            headers={**self._headers(content_type), "x-upsert": "true"},
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        return f"{self.base_url}/storage/v1/object/public/{self.bucket}/{filename}"

    def delete(self, ref: str) -> None:
        filename = ref.rsplit("/", 1)[-1]
        try:
            requests.delete(
                f"{self.base_url}/storage/v1/object/{self.bucket}/{filename}",
                headers=self._headers(),
                timeout=TIMEOUT,
            )
        except requests.RequestException:
            pass


def build_media_store(directory: str | Path | None = None) -> MediaStore:
    """Pick Supabase Storage when configured (and not forced to SQLite)."""
    backend = (get_env("STORAGE_BACKEND") or "auto").lower()
    url = get_env("SUPABASE_URL")
    key = get_env("SUPABASE_KEY")
    if backend != "sqlite" and url and key:
        return SupabaseMediaStore(url, key)
    return LocalMediaStore(directory or get_env("UPLOADS_DIR", "uploads"))
