
import pytest

from pydantic import ValidationError

from app.schemas.websocket import (
    AuthMessage,
    StartWorkoutMessage,
    PoseFrameMessage,
    MissingPoseMessage,
    client_message_adapter,
)

def test_auth_message():

    message = client_message_adapter.validate_python({
        "type": "auth",
        "access_token": "test-token",
    })

    assert isinstance(message, AuthMessage)

    assert message.access_token.get_secret_value() == (
        "test-token"
    )

def test_start_message():

    message = client_message_adapter.validate_python({
        "type": "start",
        "exercise_slug": "squat",
    })

    assert isinstance(message, StartWorkoutMessage)

    assert message.smoothing_mode == "landmark"

def test_valid_pose_message():

    message = client_message_adapter.validate_python({

        "type": "pose",

        "frame": {
            "landmarks": [
                {
                    "x": 0.5,
                    "y": 0.5,
                    "visibility": 0.95,
                }
                for _ in range(33)
            ],

            "frame_width": 1280,

            "frame_height": 720,

            "timestamp_ms": 100,
        },
    })

    assert isinstance(message, PoseFrameMessage)

    assert len(message.frame.landmarks) == 33

def test_missing_pose_message():

    message = client_message_adapter.validate_python({
        "type": "no_pose",
        "timestamp_ms": 100,
    })

    assert isinstance(message, MissingPoseMessage)

def test_unknown_message_type():

    with pytest.raises(ValidationError):

        client_message_adapter.validate_python({
            "type": "unknown",
        })

def test_invalid_smoothing_mode():

    with pytest.raises(ValidationError):

        client_message_adapter.validate_python({
            "type": "start",
            "exercise_slug": "squat",
            "smoothing_mode": "invalid",
        })

def test_invalid_pose_landmark_count():

    with pytest.raises(ValidationError):

        client_message_adapter.validate_python({

            "type": "pose",

            "frame": {
                "landmarks": [],
                "frame_width": 1280,
                "frame_height": 720,
                "timestamp_ms": 100,
            },
        })

def test_unexpected_message_fields():

    with pytest.raises(ValidationError):

        client_message_adapter.validate_python({
            "type": "ping",
            "unexpected_field": True,
        })