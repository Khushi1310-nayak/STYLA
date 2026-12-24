"""Authentication helpers: API keys and Supabase user JWTs.

Callers resolve to one of:
- ``master``  - the STYLA_API_KEY from the environment (full access)
- ``api_key`` - a generated key (optionally bound to one user_id)
- ``user``    - a Supabase Auth access token (HS256 JWT, sub = user id)
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Caller:
    kind: str  # "master" | "api_key" | "user"
    user_id: str | None = None  # binding for api_key callers, sub for user callers

    @property
    def is_master(self) -> bool:
        return self.kind == "master"

    def can_access(self, user_id: str) -> bool:
        """Master keys access everything; others only their own resources."""
        return self.is_master or self.user_id == user_id


def hash_key(raw_key: str) -> str:
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


def _b64url_decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(segment + padding)


def verify_supabase_jwt(token: str, secret: str, *, now: float | None = None) -> dict[str, Any] | None:
    """Verify a Supabase Auth access token (HS256).

    Returns the claims when the signature, expiry and audience are valid,
    otherwise None. The project JWT secret lives in Supabase dashboard ->
    Project Settings -> API -> JWT Secret.
    """
    if not secret or token.count(".") != 2:
        return None
    header_segment, payload_segment, signature_segment = token.split(".")
    try:
        header = json.loads(_b64url_decode(header_segment))
        claims = json.loads(_b64url_decode(payload_segment))
        signature = _b64url_decode(signature_segment)
    except Exception:
        return None
    if header.get("alg") != "HS256":
        return None

    signing_input = f"{header_segment}.{payload_segment}".encode("ascii")
    expected = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    if not hmac.compare_digest(expected, signature):
        return None

    current = now if now is not None else time.time()
    exp = claims.get("exp")
    if not isinstance(exp, (int, float)) or exp <= current:
        return None
    if claims.get("aud") not in (None, "authenticated"):
        return None
    if not claims.get("sub"):
        return None
    return claims
