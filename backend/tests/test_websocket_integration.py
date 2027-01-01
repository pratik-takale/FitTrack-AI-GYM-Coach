
import time

from contextlib import contextmanager
from uuid import uuid4

import pytest

from fastapi import WebSocketDisconnect
from sqlalchemy import delete
from sqlalchemy.engine import make_url

from app.core.config import settings
from app.db.session import SessionLocal
from app.models import User

from app.websockets import workout as workout_module

from app.websockets.auth import WebSocketAuthError

from app.websockets.connection_manager import (
    connection_manager,
)

from app.websockets.connection_monitor import (
    ConnectionMonitor,
)

from app.websockets.rate_limiter import (
    MessageRateLimiter,
)

from app.schemas.replay import MissingPoseFrame

from scripts.generate_sample_pose import build_sample


WS_URL = f"{settings.API_V1_PREFIX}/ws/workout"

AUTH_URL = f"{settings.API_V1_PREFIX}/auth"

HEADERS = {
    "origin": "http://localhost:5173"
}


@pytest.fixture(autouse=True)
def require_test_database():

    if (
        settings.APP_ENV != "testing"
        or make_url(settings.DATABASE_URL).database
        != "fittrack_test_db"
    ):

        pytest.skip(
            "Dedicated testing database required"
        )


@pytest.fixture
def access_token(client, require_test_database):

    unique_id = uuid4().hex

    user_data = {
        "username": f"ws_{unique_id}",
        "email": f"ws_{unique_id}@example.com",
        "password": "TestPassword@2027",
    }

    try:

        register = client.post(
            f"{AUTH_URL}/register",
            json=user_data,
        )

        assert register.status_code == 201

        login = client.post(
            f"{AUTH_URL}/login",
            json={
                "email": user_data["email"],
                "password": user_data["password"],
            },
        )

        assert login.status_code == 200

        yield login.json()["access_token"]

    finally:

        with SessionLocal.begin() as db:

            db.execute(
                delete(User).where(
                    User.email == user_data["email"]
                )
            )


@contextmanager
def authenticated_socket(client, access_token):

    with client.websocket_connect(
        WS_URL,
        headers=HEADERS,
    ) as websocket:

        websocket.send_json({
            "type": "auth",
            "access_token": access_token,
        })

        response = websocket.receive_json()

        assert response["type"] == "authenticated"

        yield websocket


# Authentication tests

def test_websocket_authentication(
    client,
    access_token,
):

    with authenticated_socket(
        client, access_token
    ):

        assert connection_manager.active_count >= 1


def test_invalid_websocket_token(client):

    with client.websocket_connect(
        WS_URL,
        headers=HEADERS,
    ) as websocket:

        websocket.send_json({
            "type": "auth",
            "access_token": "invalid-token",
        })

        with pytest.raises(WebSocketDisconnect) as exc:

            websocket.receive_json()

        assert exc.value.code == 1008


def test_invalid_origin(client):

    with pytest.raises(WebSocketDisconnect) as exc:

        with client.websocket_connect(
            WS_URL,
            headers={
                "origin": "https://untrusted.example.com"
            },
        ):

            pass

    assert exc.value.code == 1008


def test_authentication_required_first(client):

    with client.websocket_connect(
        WS_URL,
        headers=HEADERS,
    ) as websocket:

        websocket.send_json({
            "type": "start",
            "exercise_slug": "squat",
        })

        with pytest.raises(WebSocketDisconnect) as exc:

            websocket.receive_json()

        assert exc.value.code == 1008


# Message handling tests

def test_websocket_ping(client, access_token):

    with authenticated_socket(
        client, access_token
    ) as websocket:

        websocket.send_json({
            "type": "ping",
        })

        assert websocket.receive_json() == {
            "type": "pong",
        }


def test_pose_before_workout(
    client,
    access_token,
):

    frame = build_sample().frames[0]

    with authenticated_socket(
        client, access_token
    ) as websocket:

        websocket.send_json({
            "type": "pose",
            "frame": frame.model_dump(mode="json"),
        })

        response = websocket.receive_json()

        assert response["type"] == "error"

        assert response["code"] == "NO_ACTIVE_WORKOUT"


def test_invalid_message(client, access_token):

    with authenticated_socket(
        client, access_token
    ) as websocket:

        websocket.send_json({
            "type": "unknown",
        })

        response = websocket.receive_json()

        assert response["code"] == "INVALID_MESSAGE"

        # Connection should remain usable.
        websocket.send_json({
            "type": "ping",
        })

        assert websocket.receive_json()["type"] == "pong"


def test_unsupported_exercise(
    client,
    access_token,
):

    with authenticated_socket(
        client, access_token
    ) as websocket:

        websocket.send_json({
            "type": "start",
            "exercise_slug": "unsupported",
        })

        response = websocket.receive_json()

        assert response["code"] == (
            "UNSUPPORTED_EXERCISE"
        )


# Exercise detection tests

def test_complete_workout_replay(
    client,
    access_token,
):

    sequence = build_sample()

    with authenticated_socket(
        client, access_token
    ) as websocket:

        websocket.send_json({
            "type": "start",

            "exercise_slug": sequence.exercise_slug,

            "smoothing_mode": "landmark",
        })

        assert websocket.receive_json()["type"] == (
            "workout_started"
        )

        for frame in sequence.frames:

            if isinstance(frame, MissingPoseFrame):

                websocket.send_json({
                    "type": "no_pose",

                    "timestamp_ms": frame.timestamp_ms,
                })

            else:

                websocket.send_json({
                    "type": "pose",

                    "frame": frame.model_dump(
                        mode="json"
                    ),
                })

            response = websocket.receive_json()

            assert response["type"] == "detection"

            # Simulate a 20 FPS pose stream.
            time.sleep(0.05)

        websocket.send_json({
            "type": "stop",
        })

        result = websocket.receive_json()

        assert result["type"] == "workout_stopped"

        assert result["reps"] == sequence.expected_reps


def test_duplicate_pose_frame(
    client,
    access_token,
):

    frame = build_sample().frames[0]

    with authenticated_socket(
        client, access_token
    ) as websocket:

        websocket.send_json({
            "type": "start",
            "exercise_slug": "squat",
        })

        websocket.receive_json()

        payload = {
            "type": "pose",
            "frame": frame.model_dump(mode="json"),
        }

        websocket.send_json(payload)

        assert websocket.receive_json()["type"] == (
            "detection"
        )

        websocket.send_json(payload)

        response = websocket.receive_json()

        assert response["code"] == "OUTDATED_FRAME"


# Protection tests

def test_websocket_rate_limit(
    client,
    access_token,
    monkeypatch,
):

    monkeypatch.setattr(
        workout_module,
        "MessageRateLimiter",
        lambda: MessageRateLimiter(
            rate=0.001,
            burst=2,
        ),
    )

    with authenticated_socket(
        client, access_token
    ) as websocket:

        for _ in range(2):

            websocket.send_json({
                "type": "ping"
            })

            assert websocket.receive_json()["type"] == (
                "pong"
            )

        websocket.send_json({
            "type": "ping"
        })

        response = websocket.receive_json()

        assert response["code"] == (
            "RATE_LIMIT_EXCEEDED"
        )

        with pytest.raises(WebSocketDisconnect) as exc:

            websocket.receive_json()

        assert exc.value.code == 1008


def test_oversized_message(
    client,
    access_token,
    monkeypatch,
):

    with authenticated_socket(
        client, access_token
    ) as websocket:

        monkeypatch.setattr(
            settings,
            "WS_MAX_MESSAGE_BYTES",
            64,
        )

        websocket.send_text("x" * 65)

        with pytest.raises(WebSocketDisconnect) as exc:

            websocket.receive_json()

        assert exc.value.code == 1009


def test_session_revocation(
    client,
    access_token,
    monkeypatch,
):

    observed_revocation = []

    original_validation = (
        workout_module.validate_auth_context
    )

    def track_validation(context):

        try:

            original_validation(context)

        except WebSocketAuthError:

            observed_revocation.append(True)

            raise

    monkeypatch.setattr(
        workout_module,
        "validate_auth_context",
        track_validation,
    )

    monkeypatch.setattr(
        workout_module,
        "ConnectionMonitor",
        lambda context: ConnectionMonitor(
            context,
            recheck_seconds=0.05,
            idle_timeout_seconds=3,
        ),
    )

    with authenticated_socket(
        client, access_token
    ) as websocket:

        logout = client.post(
            f"{AUTH_URL}/logout",
            headers={
                "Authorization": f"Bearer {access_token}"
            },
        )

        assert logout.status_code == 204

        with pytest.raises(WebSocketDisconnect) as exc:

            websocket.receive_json()

        assert exc.value.code == 1008

        assert observed_revocation


def test_connection_cleanup(
    client,
    access_token,
):

    initial_count = connection_manager.active_count

    with authenticated_socket(
        client, access_token
    ):

        assert connection_manager.active_count == (
            initial_count + 1
        )

    assert connection_manager.active_count == initial_count

    assert connection_manager.pending_auth_count == 0


def test_connection_limit_per_user(
    client,
    access_token,
    monkeypatch,
):

    monkeypatch.setattr(
        connection_manager,
        "max_per_user",
        2,
    )

    with authenticated_socket(
        client, access_token
    ):

        with authenticated_socket(
            client, access_token
        ):

            with client.websocket_connect(
                WS_URL,
                headers=HEADERS,
            ) as third:

                third.send_json({
                    "type": "auth",

                    "access_token": access_token,
                })

                with pytest.raises(
                    WebSocketDisconnect
                ) as exc:

                    third.receive_json()

                assert exc.value.code == 1013
