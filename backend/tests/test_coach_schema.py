import json

import pytest

from pydantic import ValidationError

from app.schemas.coach import (
    CoachEvent,
    CoachEventType,
    CoachGeneratedText,
    FormIssueCode,
)

from app.prompts.coach_prompt import (
    build_coach_messages,
)


@pytest.fixture
def event_payload():

    return {
        "event_type": "set_started",
        "session_id": 1,
        "set_id": 2,
        "exercise_slug": "squat",
        "set_number": 1,
        "target_sets": 3,
        "sets_completed": 0,
        "completed_reps": 0,
        "target_reps": 10,
    }


def test_valid_coach_event(event_payload):

    event = CoachEvent(**event_payload)

    assert event.event_id is not None

    assert event.event_type == CoachEventType.SET_STARTED


def test_valid_form_issue(event_payload):

    event_payload.update(
        event_type="form_issue",
        issue_code="TORSO_TILT_CHANGE",
    )

    event = CoachEvent(**event_payload)

    assert event.issue_code == FormIssueCode.TORSO_TILT_CHANGE


def test_missing_issue_code(event_payload):

    event_payload["event_type"] = "form_issue"

    with pytest.raises(ValidationError):

        CoachEvent(**event_payload)


def test_unexpected_issue_code(event_payload):

    event_payload["issue_code"] = "TORSO_TILT_CHANGE"

    with pytest.raises(ValidationError):

        CoachEvent(**event_payload)


@pytest.mark.parametrize(
    "invalid_fields",
    [
        {"completed_reps": 11},
        {"sets_completed": 4},
        {"set_number": 4},
        {"exercise_slug": "unknown"},
        {"event_type": "workout_completed"},
    ],
)
def test_invalid_coach_event(
    event_payload,
    invalid_fields,
):

    event_payload.update(invalid_fields)

    with pytest.raises(ValidationError):

        CoachEvent(**event_payload)


def test_valid_coach_response():

    response = CoachGeneratedText(
        message="Great work! Keep your movements controlled."
    )

    assert response.message


@pytest.mark.parametrize(
    "message",
    [
        "",
        "a" * 181,
        "First line\nSecond line",
    ],
)
def test_invalid_coach_response(message):

    with pytest.raises(ValidationError):

        CoachGeneratedText(message=message)


def test_coach_prompt_builder(event_payload):

    event = CoachEvent(**event_payload)

    messages = build_coach_messages(event)

    assert len(messages) == 2

    assert messages[0]["role"] == "system"

    assert messages[1]["role"] == "user"

    data = json.loads(messages[1]["content"])

    assert data["exercise_slug"] == "squat"

    assert data["event_type"] == "set_started"

    assert "session_id" not in data

    assert "set_id" not in data

    assert "event_id" not in data