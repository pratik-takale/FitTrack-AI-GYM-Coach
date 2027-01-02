from uuid import uuid4

import pytest

from fastapi.testclient import TestClient

from sqlalchemy import delete

from app.main import app

from app.db.session import (
    SessionLocal,
    engine,
)

from app.models.user import User

from app.api.browser_auth import (
    COOKIE_NAME,
    COOKIE_SECURE,
)


BASE_URL = "/api/v1/auth"

BROWSER_URL = f"{BASE_URL}/browser"

BROWSER_HEADERS = {
    "Origin": "http://localhost:5173",

    "X-FitTrack-Request": "1",
}


# --------------------------------------------------
# Test Fixtures
# --------------------------------------------------

@pytest.fixture
def browser_client():

    assert engine.url.database == "fittrack_test_db", (
        "Browser auth tests require the testing database"
    )

    with TestClient(
        app,
        base_url="https://localhost:8000",
    ) as client:

        yield client


@pytest.fixture
def browser_user(browser_client):

    unique_id = uuid4().hex[:12]

    payload = {
        "username": f"browser_{unique_id}",

        "email": f"browser_{unique_id}@example.com",

        "password": "FittrackTest!123",
    }

    try:

        response = browser_client.post(
            f"{BASE_URL}/register",

            json=payload,
        )

        assert response.status_code == 201

        yield {
            "email": payload["email"],

            "password": payload["password"],
        }

    finally:

        with SessionLocal() as db:

            db.execute(
                delete(User).where(
                    User.email == payload["email"]
                )
            )

            db.commit()


# --------------------------------------------------
# Helper
# --------------------------------------------------

def login_browser(
    client,
    credentials,
):

    response = client.post(
        f"{BROWSER_URL}/login",

        json=credentials,

        headers=BROWSER_HEADERS,
    )

    assert response.status_code == 200

    return response


# --------------------------------------------------
# Test 1: Successful Browser Login
# --------------------------------------------------

def test_browser_login(
    browser_client,
    browser_user,
):

    response = login_browser(
        browser_client,
        browser_user,
    )

    data = response.json()

    assert data["access_token"]

    assert data["token_type"] == "bearer"

    assert data["expires_in"] > 0

    # Refresh token must not appear in JSON.

    assert "refresh_token" not in data

    assert browser_client.cookies.get(
        COOKIE_NAME
    )

    cookie_header = response.headers[
        "set-cookie"
    ].lower()

    assert "httponly" in cookie_header

    assert "samesite=strict" in cookie_header

    assert "path=/" in cookie_header

    if COOKIE_SECURE:
        assert "; secure" in cookie_header

    assert response.headers[
        "cache-control"
    ] == "no-store"

    # Verify the returned access token works.

    profile = browser_client.get(
        f"{BASE_URL}/me",

        headers={
            "Authorization":
                f"Bearer {data['access_token']}"
        },
    )

    assert profile.status_code == 200

    assert profile.json()["email"] == (
        browser_user["email"]
    )


# --------------------------------------------------
# Test 2: Refresh Token Rotation
# --------------------------------------------------

def test_browser_refresh_rotation(
    browser_client,
    browser_user,
):

    login_browser(
        browser_client,
        browser_user,
    )

    old_cookie = browser_client.cookies.get(
        COOKIE_NAME
    )

    response = browser_client.post(
        f"{BROWSER_URL}/refresh",

        headers=BROWSER_HEADERS,
    )

    assert response.status_code == 200

    assert response.json()["access_token"]

    assert "refresh_token" not in response.json()

    new_cookie = browser_client.cookies.get(
        COOKIE_NAME
    )

    assert new_cookie

    assert new_cookie != old_cookie


# --------------------------------------------------
# Test 3: Refresh Token Reuse
# --------------------------------------------------

def test_browser_refresh_token_reuse(
    browser_client,
    browser_user,
):

    login_browser(
        browser_client,
        browser_user,
    )

    old_cookie = browser_client.cookies.get(
        COOKIE_NAME
    )

    refresh_response = browser_client.post(
        f"{BROWSER_URL}/refresh",

        headers=BROWSER_HEADERS,
    )

    assert refresh_response.status_code == 200

    latest_access_token = (
        refresh_response.json()["access_token"]
    )

    # Intentionally replay the previous refresh token.

    reuse_response = browser_client.post(
        f"{BROWSER_URL}/refresh",

        headers={
            **BROWSER_HEADERS,

            "Cookie":
                f"{COOKIE_NAME}={old_cookie}",
        },
    )

    assert reuse_response.status_code == 401

    # Reuse should revoke the complete session.

    profile = browser_client.get(
        f"{BASE_URL}/me",

        headers={
            "Authorization":
                f"Bearer {latest_access_token}"
        },
    )

    assert profile.status_code == 401


# --------------------------------------------------
# Test 4: Browser Logout
# --------------------------------------------------

def test_browser_logout(
    browser_client,
    browser_user,
):

    response = login_browser(
        browser_client,
        browser_user,
    )

    access_token = response.json()[
        "access_token"
    ]

    # No access token required for browser logout.

    logout_response = browser_client.post(
        f"{BROWSER_URL}/logout",

        headers=BROWSER_HEADERS,
    )

    assert logout_response.status_code == 204

    assert browser_client.cookies.get(
        COOKIE_NAME
    ) is None

    # Previous access token must no longer work.

    profile = browser_client.get(
        f"{BASE_URL}/me",

        headers={
            "Authorization":
                f"Bearer {access_token}"
        },
    )

    assert profile.status_code == 401


# --------------------------------------------------
# Test 5: Missing Refresh Cookie
# --------------------------------------------------

def test_browser_refresh_without_cookie(
    browser_client,
):

    response = browser_client.post(
        f"{BROWSER_URL}/refresh",

        headers=BROWSER_HEADERS,
    )

    assert response.status_code == 401


# --------------------------------------------------
# Test 6: Missing Browser Protection Header
# --------------------------------------------------

def test_browser_missing_csrf_header(
    browser_client,
    browser_user,
):

    response = browser_client.post(
        f"{BROWSER_URL}/login",

        json=browser_user,

        headers={
            "Origin": "http://localhost:5173"
        },
    )

    assert response.status_code == 403

    assert browser_client.cookies.get(
        COOKIE_NAME
    ) is None


# --------------------------------------------------
# Test 7: Untrusted Origin
# --------------------------------------------------

def test_browser_untrusted_origin(
    browser_client,
    browser_user,
):

    response = browser_client.post(
        f"{BROWSER_URL}/login",

        json=browser_user,

        headers={
            "Origin": "https://unauthorized.example",

            "X-FitTrack-Request": "1",
        },
    )

    assert response.status_code == 403


# --------------------------------------------------
# Test 8: Invalid Credentials
# --------------------------------------------------

def test_browser_invalid_credentials(
    browser_client,
    browser_user,
):

    response = browser_client.post(
        f"{BROWSER_URL}/login",

        json={
            "email": browser_user["email"],

            "password": "IncorrectPassword123!",
        },

        headers=BROWSER_HEADERS,
    )

    assert response.status_code == 401

    assert browser_client.cookies.get(
        COOKIE_NAME
    ) is None


# --------------------------------------------------
# Test 9: Credentialed CORS Preflight
# --------------------------------------------------

def test_browser_cors_preflight(
    browser_client,
):

    response = browser_client.options(
        f"{BROWSER_URL}/login",

        headers={
            "Origin": "http://localhost:5173",

            "Access-Control-Request-Method": "POST",

            "Access-Control-Request-Headers":
                "content-type,x-fittrack-request",
        },
    )

    assert response.status_code == 200

    assert response.headers[
        "access-control-allow-origin"
    ] == "http://localhost:5173"

    assert response.headers[
        "access-control-allow-credentials"
    ] == "true"