from datetime import datetime, timezone, timedelta
from types import SimpleNamespace

import jwt
import pytest

from app.services import auth_service
from app.security.jwt import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hash_and_verification():
    hashed = hash_password("secret123")

    assert hashed != "secret123"
    assert verify_password("secret123", hashed)
    assert not verify_password("wrong", hashed)


def test_access_token_round_trip():
    token = create_access_token({"sub": "42"})
    payload = decode_access_token(token)

    assert payload["sub"] == "42"
    assert "exp" in payload


def test_expired_access_token_is_rejected():
    expired = jwt.encode(
        {
            "sub": "42",
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
        },
        __import__("app.config.settings", fromlist=["settings"]).settings.SECRET_KEY,
        algorithm="HS256",
    )

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(expired)


def test_register_hashes_password_and_creates_user(monkeypatch):
    created = SimpleNamespace(id=1, email="user@example.com")
    monkeypatch.setattr(auth_service.user_repository, "get_by_email", lambda db, email: None)

    def create(db, data):
        assert data["email"] == "user@example.com"
        assert verify_password("secret123", data["hashed_password"])
        return created

    monkeypatch.setattr(auth_service.user_repository, "create", create)

    assert auth_service.register(object(), "user@example.com", "secret123") is created


def test_register_rejects_duplicate_email(monkeypatch):
    monkeypatch.setattr(
        auth_service.user_repository,
        "get_by_email",
        lambda db, email: SimpleNamespace(email=email),
    )

    with pytest.raises(ValueError, match="Email already registered"):
        auth_service.register(object(), "user@example.com", "secret123")


def test_login_returns_token_for_active_user(monkeypatch):
    user = SimpleNamespace(
        id=7,
        hashed_password=hash_password("secret123"),
        is_active=True,
    )
    monkeypatch.setattr(auth_service.user_repository, "get_by_email", lambda db, email: user)

    token = auth_service.login(object(), "user@example.com", "secret123")

    assert decode_access_token(token)["sub"] == "7"


@pytest.mark.parametrize("password,active", [("wrong", True), ("secret123", False)])
def test_login_rejects_bad_credentials_or_inactive_user(monkeypatch, password, active):
    user = SimpleNamespace(
        id=7,
        hashed_password=hash_password("secret123"),
        is_active=active,
    )
    monkeypatch.setattr(auth_service.user_repository, "get_by_email", lambda db, email: user)

    assert auth_service.login(object(), "user@example.com", password) is None

