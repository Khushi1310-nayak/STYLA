import base64
import hashlib
import hmac
import json
import time

import pytest
from fastapi.testclient import TestClient

from styla.api.app import create_app
from styla.auth import verify_supabase_jwt
from styla.image_validation import ImageValidationError, validate_image_bytes
from styla.media import LocalMediaStore, SupabaseMediaStore
from styla.storage.sqlite import SQLiteStorage

API_KEY = "test-master"
AUTH = {"X-API-Key": API_KEY}
JWT_SECRET = "test-jwt-secret"

PNG_1PX = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


def make_jwt(sub: str, *, secret: str = JWT_SECRET, exp_offset: int = 3600) -> str:
    def segment(data: dict) -> str:
        raw = json.dumps(data, separators=(",", ":")).encode()
        return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()

    header = segment({"alg": "HS256", "typ": "JWT"})
    payload = segment(
        {"sub": sub, "aud": "authenticated", "exp": int(time.time()) + exp_offset}
    )
    signature = hmac.new(
        secret.encode(), f"{header}.{payload}".encode(), hashlib.sha256
    ).digest()
    sig = base64.urlsafe_b64encode(signature).rstrip(b"=").decode()
    return f"{header}.{payload}.{sig}"


@pytest.fixture
def client(tmp_path):
    return TestClient(
        create_app(
            storage=SQLiteStorage(tmp_path / "api.db"),
            llm=None,
            api_key=API_KEY,
            uploads_dir=tmp_path / "uploads",
            media_store=LocalMediaStore(tmp_path / "uploads"),
            jwt_secret=JWT_SECRET,
            rate_limit_per_minute=0,
        )
    )


# -- JWT verification ---------------------------------------------------


def test_jwt_roundtrip():
    token = make_jwt("user-123")
    claims = verify_supabase_jwt(token, JWT_SECRET)
    assert claims is not None
    assert claims["sub"] == "user-123"


def test_jwt_rejects_bad_signature_and_expiry():
    token = make_jwt("user-123", secret="other-secret")
    assert verify_supabase_jwt(token, JWT_SECRET) is None

    expired = make_jwt("user-123", exp_offset=-3600)
    assert verify_supabase_jwt(expired, JWT_SECRET) is None

    assert verify_supabase_jwt("not-a-jwt", JWT_SECRET) is None
    assert verify_supabase_jwt(make_jwt("u"), "") is None


def test_jwt_es256_roundtrip():
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature

    private_key = ec.generate_private_key(ec.SECP256R1())
    numbers = private_key.public_key().public_numbers()

    def b64u(value: int) -> str:
        raw = value.to_bytes(32, "big")
        return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()

    jwk = {"kid": "test-key-1", "kty": "EC", "crv": "P-256", "x": b64u(numbers.x), "y": b64u(numbers.y)}

    def segment(data: dict) -> str:
        raw = json.dumps(data, separators=(",", ":")).encode()
        return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()

    header = segment({"alg": "ES256", "kid": "test-key-1", "typ": "JWT"})
    payload = segment({"sub": "user-9", "aud": "authenticated", "exp": int(time.time()) + 3600})
    der = private_key.sign(f"{header}.{payload}".encode(), ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(der)
    sig = r.to_bytes(32, "big") + s.to_bytes(32, "big")
    token = f"{header}.{payload}.{base64.urlsafe_b64encode(sig).rstrip(b'=').decode()}"

    claims = verify_supabase_jwt(token, "", jwks_keys=[jwk])
    assert claims is not None
    assert claims["sub"] == "user-9"

    tampered = token[:-3] + ("AAA" if not token.endswith("AAA") else "BBB")
    assert verify_supabase_jwt(tampered, "", jwks_keys=[jwk]) is None


def test_jwt_access_scoped_to_owner(client):
    own = {"Authorization": f"Bearer {make_jwt('alice')}"}
    assert client.get("/users/alice/wardrobe", headers=own).status_code == 200
    assert client.get("/users/bob/wardrobe", headers=own).status_code == 403

    expired = {"Authorization": f"Bearer {make_jwt('alice', exp_offset=-10)}"}
    assert client.get("/users/alice/wardrobe", headers=expired).status_code == 401


# -- API key scoping ------------------------------------------------------


def test_bound_key_only_accesses_its_user(client):
    created = client.post("/keys", json={"name": "alice-key", "user_id": "alice"}, headers=AUTH)
    assert created.status_code == 201
    key = {"X-API-Key": created.json()["key"]}

    assert client.get("/users/alice/wardrobe", headers=key).status_code == 200
    assert client.get("/users/bob/wardrobe", headers=key).status_code == 403
    assert (
        client.post("/stylize", json={"user_id": "bob"}, headers=key).status_code == 403
    )


def test_unbound_key_cannot_access_user_data(client):
    created = client.post("/keys", json={"name": "free-key"}, headers=AUTH)
    key = {"X-API-Key": created.json()["key"]}
    assert client.get("/users/alice/wardrobe", headers=key).status_code == 403
    # master key still can
    assert client.get("/users/alice/wardrobe", headers=AUTH).status_code == 200


# -- Rate limiting ----------------------------------------------------------


def test_rate_limit_returns_429(tmp_path):
    app = create_app(
        storage=SQLiteStorage(tmp_path / "api.db"),
        llm=None,
        api_key=API_KEY,
        uploads_dir=tmp_path / "uploads",
        media_store=LocalMediaStore(tmp_path / "uploads"),
        jwt_secret="",
        rate_limit_per_minute=2,
    )
    limited = TestClient(app, raise_server_exceptions=False)
    assert limited.get("/users/u1/wardrobe", headers=AUTH).status_code == 200
    assert limited.get("/users/u1/wardrobe", headers=AUTH).status_code == 200
    third = limited.get("/users/u1/wardrobe", headers=AUTH)
    assert third.status_code == 429
    assert third.headers.get("Retry-After") == "60"


# -- Image validation -------------------------------------------------------


def test_validate_image_accepts_real_png():
    assert validate_image_bytes(PNG_1PX, "image/png") == "image/png"


def test_validate_image_rejects_garbage():
    with pytest.raises(ImageValidationError):
        validate_image_bytes(b"this is not an image", "image/png")


def test_validate_image_rejects_truncated():
    with pytest.raises(ImageValidationError):
        validate_image_bytes(PNG_1PX[:40], "image/png")


def test_validate_image_rejects_mismatched_type():
    with pytest.raises(ImageValidationError):
        validate_image_bytes(PNG_1PX, "image/jpeg")


def test_scan_rejects_fake_image(client):
    response = client.post(
        "/users/u1/wardrobe/scan",
        files={"file": ("fake.png", b"not really a png", "image/png")},
        headers=AUTH,
    )
    assert response.status_code == 415


# -- Media stores -----------------------------------------------------------


def test_local_media_store_roundtrip(tmp_path):
    store = LocalMediaStore(tmp_path / "uploads")
    ref = store.save(PNG_1PX, "image/png")
    assert ref.endswith(".png")
    assert (tmp_path / "uploads" / ref).read_bytes() == PNG_1PX
    store.delete(ref)
    assert not (tmp_path / "uploads" / ref).exists()


def test_supabase_media_store_contract(monkeypatch):
    calls: dict = {}

    class FakeResponse:
        status_code = 200
        text = "{}"

        def raise_for_status(self):
            return None

    def fake_post(url, json=None, data=None, headers=None, timeout=None):
        calls.setdefault("posts", []).append((url, headers))
        return FakeResponse()

    monkeypatch.setattr("styla.media.requests.post", fake_post)
    monkeypatch.setattr("styla.media.requests.delete", lambda *a, **k: FakeResponse())

    store = SupabaseMediaStore("https://proj.supabase.co", "service-key")
    ref = store.save(PNG_1PX, "image/png")

    assert ref.startswith("https://proj.supabase.co/storage/v1/object/public/wardrobe/")
    assert ref.endswith(".png")
    urls = [url for url, _ in calls["posts"]]
    assert any("/storage/v1/bucket" in url for url in urls)
    assert any("/storage/v1/object/wardrobe/" in url for url in urls)
