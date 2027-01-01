
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.websockets.auth import WebSocketAuthContext

from app.websockets.connection_manager import (
    ConnectionManager,
    WorkoutAlreadyActiveError,
    NoActiveWorkoutError,
)

from app.detectors.registry import UnsupportedExerciseError


def make_auth(user_id=1):

    return WebSocketAuthContext(
        user_id=user_id,

        session_id=uuid4(),

        token_expires_at=(
            datetime.now(timezone.utc)
            + timedelta(minutes=15)
        ),
    )


def test_register_connection():

    manager = ConnectionManager()

    connection = manager.register(
        MagicMock(),
        make_auth(),
    )

    assert manager.active_count == 1

    assert manager.get(
        connection.connection_id
    ) is connection


def test_unregister_connection():

    manager = ConnectionManager()

    connection = manager.register(
        MagicMock(),
        make_auth(),
    )

    connection.start_workout("squat")

    manager.unregister(
        connection.connection_id
    )

    assert manager.active_count == 0

    assert connection.engine is None


def test_multiple_connections_same_user():

    manager = ConnectionManager()

    first = manager.register(
        MagicMock(),
        make_auth(user_id=1),
    )

    second = manager.register(
        MagicMock(),
        make_auth(user_id=1),
    )

    assert first.connection_id != second.connection_id

    assert manager.count_by_user(1) == 2


def test_independent_detection_engines():

    manager = ConnectionManager()

    first = manager.register(
        MagicMock(),
        make_auth(user_id=1),
    )

    second = manager.register(
        MagicMock(),
        make_auth(user_id=2),
    )

    first.start_workout("squat")

    second.start_workout("squat")

    assert first.engine is not second.engine

    assert first.engine.reps == 0

    assert second.engine.reps == 0


def test_start_workout():

    manager = ConnectionManager()

    connection = manager.register(
        MagicMock(),
        make_auth(),
    )

    response = connection.start_workout(
        "pushup",
        "landmark",
    )

    assert connection.has_active_workout is True

    assert response.type == "workout_started"

    assert response.exercise_slug == "pushup"

    assert response.reps == 0


def test_duplicate_workout():

    manager = ConnectionManager()

    connection = manager.register(
        MagicMock(),
        make_auth(),
    )

    connection.start_workout("squat")

    with pytest.raises(WorkoutAlreadyActiveError):

        connection.start_workout("pushup")


def test_stop_workout():

    manager = ConnectionManager()

    connection = manager.register(
        MagicMock(),
        make_auth(),
    )

    connection.start_workout("lunges")

    response = connection.stop_workout()

    assert response.type == "workout_stopped"

    assert response.exercise_slug == "lunges"

    assert connection.has_active_workout is False


def test_no_active_workout():

    manager = ConnectionManager()

    connection = manager.register(
        MagicMock(),
        make_auth(),
    )

    with pytest.raises(NoActiveWorkoutError):

        connection.require_engine()


def test_unsupported_workout():

    manager = ConnectionManager()

    connection = manager.register(
        MagicMock(),
        make_auth(),
    )

    with pytest.raises(UnsupportedExerciseError):

        connection.start_workout("unknown")

    assert connection.has_active_workout is False
