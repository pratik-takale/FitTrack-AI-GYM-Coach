import asyncio

from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.schemas.coach import (
    CoachEvent,
    CoachFeedbackResponse,
)

from app.services.coach_llm import (
    CoachGenerationError,
)

from app.services.coach_fallback import (
    build_fallback_feedback,
)

from app.services.coach_service import CoachService


def make_event(
    event_type="set_started",
    issue_code=None,
):

    completed_reps = 0

    sets_completed = 0

    set_number = 1

    if event_type == "set_completed":

        completed_reps = 10

        sets_completed = 1

    elif event_type == "workout_completed":

        completed_reps = 10

        sets_completed = 3

        set_number = 3

    return CoachEvent(
        event_type=event_type,
        session_id=1,
        set_id=2,
        exercise_slug="squat",
        set_number=set_number,
        target_sets=3,
        sets_completed=sets_completed,
        completed_reps=completed_reps,
        target_reps=10,
        issue_code=issue_code,
    )


@pytest.mark.parametrize(
    "event_type",
    [
        "workout_started",
        "set_started",
        "set_completed",
        "workout_completed",
        "no_pose_detected",
    ],
)
def test_fallback_event_feedback(event_type):

    event = make_event(event_type)

    result = build_fallback_feedback(event)

    assert result.message

    assert result.source == "fallback"

    assert result.model_name is None

    assert result.event_id == event.event_id


@pytest.mark.parametrize(
    "issue_code",
    [
        "HIP_BELOW_BODY_LINE",
        "HIP_ABOVE_BODY_LINE",
        "UPPER_ARM_DRIFT",
        "TORSO_TILT_CHANGE",
    ],
)
def test_form_issue_fallback(issue_code):

    event = make_event(
        event_type="form_issue",
        issue_code=issue_code,
    )

    result = build_fallback_feedback(event)

    assert result.message

    assert result.source == "fallback"


def test_coach_llm_success():

    event = make_event()

    expected = CoachFeedbackResponse(
        event_id=event.event_id,
        session_id=event.session_id,
        set_id=event.set_id,
        event_type=event.event_type,
        message="Great work! Keep your movements controlled.",
        source="llm",
        model_name="openai/gpt-oss-120b",
    )

    llm = SimpleNamespace(
        generate_feedback=AsyncMock(
            return_value=expected
        )
    )

    service = CoachService(llm)

    result = asyncio.run(
        service.generate_feedback(event)
    )

    assert result.source == "llm"

    llm.generate_feedback.assert_awaited_once_with(event)


def test_coach_llm_failure():

    event = make_event()

    llm = SimpleNamespace(
        generate_feedback=AsyncMock(
            side_effect=CoachGenerationError(
                "timeout"
            )
        )
    )

    service = CoachService(llm)

    result = asyncio.run(
        service.generate_feedback(event)
    )

    assert result.source == "fallback"

    assert result.message


def test_coach_without_llm():

    event = make_event()

    service = CoachService()

    result = asyncio.run(
        service.generate_feedback(event)
    )

    assert result.source == "fallback"


@pytest.mark.parametrize(
    "event_type, issue_code",
    [
        ("form_issue", "TORSO_TILT_CHANGE"),
        ("no_pose_detected", None),
    ],
)
def test_local_events_skip_llm(
    event_type,
    issue_code,
):

    event = make_event(
        event_type=event_type,
        issue_code=issue_code,
    )

    llm = SimpleNamespace(
        generate_feedback=AsyncMock()
    )

    service = CoachService(llm)

    result = asyncio.run(
        service.generate_feedback(event)
    )

    assert result.source == "fallback"

    llm.generate_feedback.assert_not_awaited()