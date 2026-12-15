import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.modules.auth.schemas import ProfileUpdateRequest, RegisterRequest
from app.modules.auth.security import (
    SlidingWindowRateLimiter,
    _totp_at,
    generate_totp_secret,
    hash_password,
    hash_token,
    verify_password,
    verify_totp,
)


def test_argon2id_password_hashing_and_verification() -> None:
    raw = "CitSkillBridge!2026"
    hashed = hash_password(raw)
    assert hashed.startswith("$argon2id$")
    assert verify_password(raw, hashed) is True
    assert verify_password("WrongPassword!2026", hashed) is False


def test_totp_mfa_verification() -> None:
    import time

    secret = generate_totp_secret()
    step = int(time.time()) // 30
    valid_code = _totp_at(secret, step)
    assert verify_totp(secret, valid_code) is True
    assert verify_totp(secret, "000000") is False or valid_code == "000000"
    assert verify_totp(secret, "abcdef") is False


def test_token_hashing_is_deterministic_and_non_plaintext() -> None:
    token = "sample-secret-token-value"
    digest = hash_token(token)
    assert digest != token
    assert len(digest) == 64
    assert digest == hash_token(token)


def test_register_and_profile_reject_role_escalation_fields() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="student@cit.edu.in",
            password="StrongPassword123!",
            full_name="Test Student",
            role="ADMIN",  # type: ignore[call-arg]
        )

    with pytest.raises(ValidationError):
        ProfileUpdateRequest(
            full_name="Updated Name",
            role="ADMIN",  # type: ignore[call-arg]
        )


def test_rate_limiter_enforces_429() -> None:
    limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=60)
    limiter.check("127.0.0.1:/auth/login")
    limiter.check("127.0.0.1:/auth/login")
    with pytest.raises(HTTPException) as exc_info:
        limiter.check("127.0.0.1:/auth/login")
    assert exc_info.value.status_code == 429


def test_protected_endpoints_require_authentication() -> None:
    client = TestClient(app)
    assert client.get("/api/v1/users/me").status_code == 401
    assert client.patch("/api/v1/users/me", json={"full_name": "X"}).status_code == 401
    assert client.get("/api/v1/admin/audit-events").status_code == 401
