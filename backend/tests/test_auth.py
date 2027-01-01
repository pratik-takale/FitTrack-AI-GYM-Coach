
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
import pytest

from sqlalchemy import delete, select
from sqlalchemy.engine import make_url

from app.core.config import settings
from app.core.security import (
    JWT_ALGORITHM,
    decode_access_token,
)
from app.db.session import SessionLocal
from app.models import User


PREFIX = f"{settings.API_V1_PREFIX}/auth"


@pytest.fixture(autouse=True)
def require_test_database():
    if (
        settings.APP_ENV != "testing"
        or make_url(settings.DATABASE_URL).database
        != "fittrack_test_db"
    ):
        pytest.skip("Dedicated testing database required")


@pytest.fixture
def account(client, require_test_database):
    unique_id = uuid4().hex

    data = {
        "username": f"test_{unique_id}",
        "email": f"test_{unique_id}@example.com",
        "password": "TestPassword@2027",
    }

    try:
        response = client.post(
            f"{PREFIX}/register",
            json=data,
        )

        assert response.status_code == 201

        yield data, response.json()

    finally:
        with SessionLocal.begin() as db:
            db.execute(
                delete(User).where(
                    User.email == data["email"]
                )
            )


def login(client, account):
    data, _ = account

    response = client.post(
        f"{PREFIX}/login",
        json={
            "email": data["email"],
            "password": data["password"],
        },
    )

    assert response.status_code == 200

    return response.json()


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


# Registration tests

def test_user_registration(account):
    data, user = account

    assert user["username"] == data["username"]
    assert user["email"] == data["email"]
    assert user["is_active"] is True
    assert "password" not in user
    assert "password_hash" not in user

    with SessionLocal() as db:
        stored_user = db.scalar(
            select(User).where(
                User.email == data["email"]
            )
        )

        assert stored_user.password_hash != data["password"]
        assert stored_user.password_hash.startswith("$argon2id$")


def test_duplicate_registration(client, account):
    data, _ = account

    response = client.post(
        f"{PREFIX}/register",
        json=data,
    )

    assert response.status_code == 409


def test_invalid_registration(client):
    response = client.post(
        f"{PREFIX}/register",
        json={
            "username": "a",
            "email": "invalid-email",
            "password": "short-secret",
        },
    )

    # Invalid username and email
    assert response.status_code == 422

    assert "short-secret" not in response.text


# Login tests

def test_successful_login(client, account):
    tokens = login(client, account)

    assert "access_token" in tokens
    assert "refresh_token" in tokens
    assert tokens["token_type"] == "bearer"

    assert tokens["expires_in"] == (
        settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


def test_invalid_password(client, account):
    data, _ = account

    response = client.post(
        f"{PREFIX}/login",
        json={
            "email": data["email"],
            "password": "wrongpassword",
        },
    )

    assert response.status_code == 401


# Protected route tests

def test_missing_access_token(client):
    response = client.get(f"{PREFIX}/me")

    assert response.status_code == 401


def test_invalid_access_token(client):
    response = client.get(
        f"{PREFIX}/me",
        headers=auth_headers("invalid-token"),
    )

    assert response.status_code == 401


def test_get_current_user(client, account):
    data, _ = account
    tokens = login(client, account)

    response = client.get(
        f"{PREFIX}/me",
        headers=auth_headers(tokens["access_token"]),
    )

    assert response.status_code == 200
    assert response.json()["email"] == data["email"]


def test_expired_access_token(client, account):
    tokens = login(client, account)

    payload = decode_access_token(
        tokens["access_token"]
    )

    now = datetime.now(timezone.utc)

    payload["iat"] = now - timedelta(minutes=2)
    payload["exp"] = now - timedelta(minutes=1)

    expired_token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithm=JWT_ALGORITHM,
    )

    response = client.get(
        f"{PREFIX}/me",
        headers=auth_headers(expired_token),
    )

    assert response.status_code == 401


# Refresh token tests

def test_refresh_token_rotation(client, account):
    old_tokens = login(client, account)

    response = client.post(
        f"{PREFIX}/refresh",
        json={
            "refresh_token": old_tokens["refresh_token"],
        },
    )

    assert response.status_code == 200

    new_tokens = response.json()

    assert new_tokens["access_token"] != (
        old_tokens["access_token"]
    )

    assert new_tokens["refresh_token"] != (
        old_tokens["refresh_token"]
    )

    profile = client.get(
        f"{PREFIX}/me",
        headers=auth_headers(new_tokens["access_token"]),
    )

    assert profile.status_code == 200


def test_refresh_token_reuse(client, account):
    original = login(client, account)

    rotated = client.post(
        f"{PREFIX}/refresh",
        json={
            "refresh_token": original["refresh_token"],
        },
    )

    assert rotated.status_code == 200

    new_tokens = rotated.json()

    reused = client.post(
        f"{PREFIX}/refresh",
        json={
            "refresh_token": original["refresh_token"],
        },
    )

    assert reused.status_code == 401

    # Entire session must be revoked
    profile = client.get(
        f"{PREFIX}/me",
        headers=auth_headers(new_tokens["access_token"]),
    )

    assert profile.status_code == 401

    refresh = client.post(
        f"{PREFIX}/refresh",
        json={
            "refresh_token": new_tokens["refresh_token"],
        },
    )

    assert refresh.status_code == 401


def test_invalid_refresh_token(client):
    response = client.post(
        f"{PREFIX}/refresh",
        json={"refresh_token": "x" * 43},
    )

    assert response.status_code == 401


# Logout tests

def test_logout_and_session_revocation(client, account):
    tokens = login(client, account)

    response = client.post(
        f"{PREFIX}/logout",
        headers=auth_headers(tokens["access_token"]),
    )

    assert response.status_code == 204

    profile = client.get(
        f"{PREFIX}/me",
        headers=auth_headers(tokens["access_token"]),
    )

    assert profile.status_code == 401

    refresh = client.post(
        f"{PREFIX}/refresh",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert refresh.status_code == 401


def test_inactive_user(client, account):
    data, user = account
    tokens = login(client, account)

    with SessionLocal.begin() as db:
        stored_user = db.get(User, user["id"])
        stored_user.is_active = False

    response = client.post(
        f"{PREFIX}/login",
        json={
            "email": data["email"],
            "password": data["password"],
        },
    )

    assert response.status_code == 401

    profile = client.get(
        f"{PREFIX}/me",
        headers=auth_headers(tokens["access_token"]),
    )

    assert profile.status_code == 401

    refresh = client.post(
        f"{PREFIX}/refresh",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert refresh.status_code == 401
