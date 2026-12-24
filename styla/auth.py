"""Authentication helpers: API keys and Supabase user JWTs.

Callers resolve to one of:
- ``master``  - the STYLA_API_KEY from the environment (full access)
- ``api_key`` - a generated key (optionally bound to one user_id)
- ``user``    - a Supabase Auth access token (sub = user id), verified either
  with the legacy HS256 JWT secret or, for projects on the new signing keys,
  via the project's ES256 JWKS endpoint.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
import time
from dataclasses import dataclass
from typing import Any

import requests

logger = logging.getLogger("STYLA.auth")

JWKS_TTL_SECONDS = 3600
_jwks_cache: dict[str, tuple[dict[str, Any], float]] = {}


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


def _b64url_to_int(segment: str) -> int:
    return int.from_bytes(_b64url_decode(segment), "big")


def _fetch_jwk(jwks_url: str, kid: str) -> dict[str, Any] | None:
    cached = _jwks_cache.get(kid)
    if cached and time.time() - cached[1] < JWKS_TTL_SECONDS:
        return cached[0]
    try:
        response = requests.get(jwks_url, timeout=10)
        response.raise_for_status()
        keys = response.json().get("keys", [])
    except Exception as exc:
        logger.warning("Could not fetch JWKS from %s: %s", jwks_url, exc)
        return cached[0] if cached else None
    for key in keys:
        if key.get("kid"):
            _jwks_cache[key["kid"]] = (key, time.time())
    entry = _jwks_cache.get(kid)
    return entry[0] if entry else None


def _verify_es256(signing_input: bytes, signature: bytes, jwk: dict[str, Any]) -> bool:
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
        from cryptography.hazmat.primitives import hashes

        if jwk.get("kty") != "EC":
            return False
        public_numbers = ec.EllipticCurvePublicNumbers(
            _b64url_to_int(jwk["x"]),
            _b64url_to_int(jwk["y"]),
            ec.SECP256R1(),
        )
        public_key = public_numbers.public_key()
        if len(signature) != 64:
            return False
        r = int.from_bytes(signature[:32], "big")
        s = int.from_bytes(signature[32:], "big")
        der_signature = encode_dss_signature(r, s)
        public_key.verify(der_signature, signing_input, ec.ECDSA(hashes.SHA256()))
        return True
    except InvalidSignature:
        return False
    except Exception as exc:
        logger.warning("ES256 verification error: %s", exc)
        return False


def verify_supabase_jwt(
    token: str,
    secret: str = "",
    *,
    jwks_url: str | None = None,
    jwks_keys: list[dict[str, Any]] | None = None,
    now: float | None = None,
) -> dict[str, Any] | None:
    """Verify a Supabase Auth access token.

    HS256 projects verify with the legacy JWT secret; ES256 projects (the
    current default) verify against the project's JWKS. Returns the claims
    when signature, expiry and audience are valid, otherwise None.
    """
    if token.count(".") != 2:
        return None
    header_segment, payload_segment, signature_segment = token.split(".")
    try:
        header = json.loads(_b64url_decode(header_segment))
        claims = json.loads(_b64url_decode(payload_segment))
        signature = _b64url_decode(signature_segment)
    except Exception:
        return None

    signing_input = f"{header_segment}.{payload_segment}".encode("ascii")
    alg = header.get("alg")
    if alg == "HS256":
        if not secret:
            return None
        expected = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
        if not hmac.compare_digest(expected, signature):
            return None
    elif alg == "ES256":
        kid = str(header.get("kid") or "")
        jwk = None
        if jwks_keys:
            jwk = next((k for k in jwks_keys if k.get("kid") == kid or not kid), None)
        elif jwks_url and kid:
            jwk = _fetch_jwk(jwks_url, kid)
        if jwk is None or not _verify_es256(signing_input, signature, jwk):
            return None
    else:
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
