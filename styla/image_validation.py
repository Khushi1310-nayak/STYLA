"""Byte-level image validation with Pillow.

Content-Type headers are client claims - this module opens the actual bytes,
fully decodes them, and checks the real format and size before anything else
touches the file.
"""

from __future__ import annotations

import io

from PIL import Image, UnidentifiedImageError

ALLOWED_FORMATS = {
    "JPEG": "image/jpeg",
    "PNG": "image/png",
    "WEBP": "image/webp",
    "GIF": "image/gif",
}

MAX_PIXELS = 50_000_000


class ImageValidationError(ValueError):
    """Raised when uploaded bytes are not a safe, decodable image."""


def validate_image_bytes(data: bytes, declared_content_type: str | None = None) -> str:
    """Return the detected MIME type or raise ImageValidationError."""
    if not data:
        raise ImageValidationError("Empty file")

    try:
        with Image.open(io.BytesIO(data)) as image:
            detected_format = image.format
            image.verify()
    except (UnidentifiedImageError, OSError, SyntaxError) as exc:
        raise ImageValidationError("File is not a readable image") from exc

    if detected_format not in ALLOWED_FORMATS:
        raise ImageValidationError(f"Unsupported image format: {detected_format}")

    # verify() is destructive - reopen and fully decode to catch truncation.
    try:
        with Image.open(io.BytesIO(data)) as image:
            width, height = image.size
            if width <= 0 or height <= 0 or width * height > MAX_PIXELS:
                raise ImageValidationError("Image dimensions are out of range")
            image.load()
    except ImageValidationError:
        raise
    except Exception as exc:
        raise ImageValidationError("Image data is corrupt or truncated") from exc

    mime = ALLOWED_FORMATS[detected_format]
    if declared_content_type and declared_content_type != mime:
        raise ImageValidationError(
            f"Content type mismatch: declared {declared_content_type}, detected {mime}"
        )
    return mime
