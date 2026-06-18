"""Unit tests for the security primitives (no DB, no HTTP)."""

from __future__ import annotations

from app.core.config import Settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hash_is_salted_and_verifiable():
    hashed = hash_password("correct horse battery")
    assert hashed != "correct horse battery"
    assert hash_password("correct horse battery") != hashed  # unique salt each time
    assert verify_password("correct horse battery", hashed)
    assert not verify_password("wrong password", hashed)


def test_verify_password_handles_garbage_hash():
    assert verify_password("anything", "not-a-bcrypt-hash") is False


def test_jwt_round_trip_preserves_claims():
    settings = Settings(jwt_secret="unit-secret", access_token_expire_minutes=5)
    token = create_access_token(subject="ada@aeroops.dev", role="admin", settings=settings)

    payload = decode_access_token(token, settings)
    assert payload["sub"] == "ada@aeroops.dev"
    assert payload["role"] == "admin"
    assert payload["exp"] > payload["iat"]
