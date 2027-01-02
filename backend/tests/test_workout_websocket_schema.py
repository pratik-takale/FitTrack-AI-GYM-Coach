import pytest

from pydantic import ValidationError

from app.schemas.websocket import (
    client_message_adapter,
    StartSessionMessage,
    StartWorkoutMessage,
    WorkoutSetStartedMessage,
    WorkoutSessionStoppedMessage,
)

from app.schemas.workout import WorkoutProgressResponse


def test_start_session_message():

    message = client_message_adapter.validate_python(
        {
            "type": "start_session",
            "session_id": 1,
            "set_id": 2,
            "smoothing_mode": "landmark",
        }
    )

    assert isinstance(message, StartSessionMessage)

    assert message.session_id == 1

    assert message.set_id == 2


@pytest.mark.parametrize(
    "invalid_fields",
    [
        {"session_id": 0},
        {"set_id": -1},
        {"session_id": "1"},
        {"smoothing_mode": "invalid"},
    ],
)
def test_invalid_start_session(invalid_fields):

    payload = {
        "type": "start_session",
        "session_id": 1,
        "set_id": 2,
        **invalid_fields,
    }

    with pytest.raises(ValidationError):

        client_message_adapter.validate_python(payload)


def test_extra_fields_rejected():

    with pytest.raises(ValidationError):

        client_message_adapter.validate_python(
            {
                "type": "start_session",
                "session_id": 1,
                "set_id": 2,
                "completed_reps": 100,
            }
        )


def test_legacy_start_message_supported():

    message = client_message_adapter.validate_python(
        {
            "type": "start",
            "exercise_slug": "squat",
            "smoothing_mode": "landmark",
        }
    )

    assert isinstance(
        message,
        StartWorkoutMessage,
    )


def test_set_started_response():

    progress = WorkoutProgressResponse(
        session_id=1,
        exercise_slug="squat",
        status="active",
        target_sets=3,
        sets_completed=0,
        current_set_number=1,
        current_set_reps=0,
        reps_per_set=10,
        total_reps=0,
        progress_percent=0.0,
    )

    message = WorkoutSetStartedMessage(
        session_id=1,
        set_id=2,
        smoothing_mode="landmark",
        progress=progress,
    )

    data = message.model_dump(mode="json")

    assert data["type"] == "set_started"

    assert data["progress"]["total_reps"] == 0


def test_session_stopped_response():

    message = WorkoutSessionStoppedMessage(
        session_id=1,
        set_id=2,
    )

    data = message.model_dump(mode="json")

    assert data["type"] == "session_stopped"

    assert data["session_id"] == 1

    assert data["set_id"] == 2