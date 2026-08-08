"""Tests for authentication module."""

import pytest
from app.core.security import get_password_hash, verify_password, create_access_token, decode_token


class TestPasswordHashing:
    def test_hash_and_verify(self):
        password = "TestPass123!"
        hashed = get_password_hash(password)
        assert hashed != password
        assert verify_password(password, hashed)

    def test_wrong_password(self):
        hashed = get_password_hash("correct")
        assert not verify_password("wrong", hashed)

    def test_empty_password(self):
        hashed = get_password_hash("")
        assert verify_password("", hashed)


class TestJWT:
    def test_create_and_decode(self):
        token = create_access_token(subject="test-user-123")
        payload = decode_token(token)
        assert payload["sub"] == "test-user-123"
        assert payload["type"] == "access"

    def test_invalid_token(self):
        with pytest.raises(Exception):
            decode_token("invalid.token.here")

    def test_extra_claims(self):
        token = create_access_token(subject="user-1", extra_claims={"role": "admin"})
        payload = decode_token(token)
        assert payload["role"] == "admin"
