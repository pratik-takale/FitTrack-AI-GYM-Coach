from types import SimpleNamespace
from unittest.mock import Mock, MagicMock

import pytest

from app.services import workout_service

from app.websockets.persistent_workout import (
    validate_persistent_stream,
)


@pytest.fixture
def connection():

    state = SimpleNamespace(
        session_id=1,
        set_id=2,
        stream_token="current-stream",
        last_validated_at=0.0,
    )

    return SimpleNamespace(
        user_id=1,
        persistent_workout=state,
    )


@pytest.fixture
def database(monkeypatch):

    db = MagicMock()

    session_factory = MagicMock()

    session_factory.return_value.__enter__.return_value = db

    monkeypatch.setattr(
        "app.websockets.persistent_workout.SessionLocal",
        session_factory,
    )

    workout_set = SimpleNamespace(
        id=2,
        status="active",
    )

    session = SimpleNamespace(
        id=1,
        stream_token="current-stream",
        status="active",
        workout_sets=[workout_set],
    )

    repository = Mock(return_value=session)

    monkeypatch.setattr(
        "app.websockets.persistent_workout."
        "workout_repository.get_owned_session",
        repository,
    )

    return session_factory, repository, session


def test_valid_stream(connection, database):

    validate_persistent_stream(
        connection,
        force=True,
    )

    assert (
        connection.persistent_workout.last_validated_at
        > 0
    )


def test_validation_interval(
    connection,
    database,
    monkeypatch,
):

    session_factory, _, _ = database

    connection.persistent_workout.last_validated_at = 100

    monkeypatch.setattr(
        "app.websockets.persistent_workout.monotonic",
        lambda: 100,
    )

    validate_persistent_stream(connection)

    session_factory.assert_not_called()


def test_stale_stream(connection, database):

    _, _, session = database

    session.stream_token = "new-stream"

    with pytest.raises(
        workout_service.StaleWorkoutStreamError
    ):

        validate_persistent_stream(
            connection,
            force=True,
        )


def test_cancelled_workout(connection, database):

    _, _, session = database

    session.status = "cancelled"

    with pytest.raises(
        workout_service.InvalidWorkoutStateError
    ):

        validate_persistent_stream(
            connection,
            force=True,
        )


def test_missing_workout(connection, database):

    _, repository, _ = database

    repository.return_value = None

    with pytest.raises(
        workout_service.WorkoutNotFoundError
    ):

        validate_persistent_stream(
            connection,
            force=True,
        )


def test_inactive_set(connection, database):

    _, _, session = database

    session.workout_sets[0].status = "completed"

    with pytest.raises(
        workout_service.InvalidWorkoutStateError
    ):

        validate_persistent_stream(
            connection,
            force=True,
        )


def test_standalone_detection_skips_validation(
    connection,
    database,
):

    session_factory, _, _ = database

    connection.persistent_workout = None

    validate_persistent_stream(
        connection,
        force=True,
    )

    session_factory.assert_not_called()