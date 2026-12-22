"""Local image storage for wardrobe photos.

Phase 3 stores uploads on disk and serves them from ``/media``. Moving to
Supabase Storage later only changes this module.
"""

from __future__ import annotations

import uuid
from pathlib import Path

EXTENSIONS = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}

MIME_BY_EXTENSION = {extension: mime for mime, extension in EXTENSIONS.items()}

MAX_IMAGE_BYTES = 10 * 1024 * 1024


def save_upload(data: bytes, content_type: str, directory: str | Path) -> str:
    """Write image bytes under a generated name and return that name."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}{EXTENSIONS.get(content_type, '.bin')}"
    (directory / filename).write_bytes(data)
    return filename
