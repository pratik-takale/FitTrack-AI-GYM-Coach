import asyncio

from types import SimpleNamespace
from unittest.mock import AsyncMock

import httpx
import pytest

from groq import APIConnectionError

from app.core.config import settings

from app.schemas.coach import CoachEvent

from app.services.groq_client import create_groq_client

from app.services.coach_llm import (
    CoachLLMService,
    CoachGenerationError,
)


@pytest.fixture
def coach_event():

    return CoachEvent(
        event_type="set_started",
        session_id=1,
        set_id=2,
        exercise_slug="squat",
        set_number=1,
        target_sets=3,
        sets_completed=0,
        completed_reps=0,
        target_reps=10,
    )


def create_mock_client(
    content,
    finish_reason="stop",
):

    response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                finish_reason=finish_reason,
                message=SimpleNamespace(
                    content=content,
                    refusal=None,
                ),
            )
        ]
    )

    return SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(
                create=AsyncMock(
                    return_value=response
                )
            )
        )
    )


def test_successful_feedback(coach_event):

    client = create_mock_client(
        '{"message": "Great work! Stay focused."}'
    )

    service = CoachLLMService(client)

    result = asyncio.run(
        service.generate_feedback(coach_event)
    )

    assert result.message == "Great work! Stay focused."

    assert result.source == "llm"

    assert result.session_id == 1


@pytest.mark.parametrize(
    "content",
    [
        "invalid-json",
        '{"message": ""}',
        '{"message": "Good work", "extra": true}',
    ],
)
def test_invalid_llm_response(
    coach_event,
    content,
):

    client = create_mock_client(content)

    service = CoachLLMService(client)

    with pytest.raises(CoachGenerationError) as exc:

        asyncio.run(
            service.generate_feedback(coach_event)
        )

    assert exc.value.reason == "invalid_response"


def test_incomplete_response(coach_event):

    client = create_mock_client(
        '{"message": "Keep going"}',
        finish_reason="length",
    )

    service = CoachLLMService(client)

    with pytest.raises(CoachGenerationError) as exc:

        asyncio.run(
            service.generate_feedback(coach_event)
        )

    assert exc.value.reason == "incomplete_response"


def test_llm_timeout(
    coach_event,
    monkeypatch,
):

    client = create_mock_client("")

    async def slow_response(**kwargs):

        await asyncio.sleep(1)

    client.chat.completions.create.side_effect = (
        slow_response
    )

    monkeypatch.setattr(
        settings,
        "GROQ_TIMEOUT_SECONDS",
        0.01,
    )

    service = CoachLLMService(client)

    with pytest.raises(CoachGenerationError) as exc:

        asyncio.run(
            service.generate_feedback(coach_event)
        )

    assert exc.value.reason == "timeout"


def test_api_failure(coach_event):

    client = create_mock_client("")

    client.chat.completions.create.side_effect = (
        APIConnectionError(
            request=httpx.Request(
                "POST",
                "https://example.com",
            )
        )
    )

    service = CoachLLMService(client)

    with pytest.raises(CoachGenerationError) as exc:

        asyncio.run(
            service.generate_feedback(coach_event)
        )

    assert exc.value.reason == "provider_error"


def test_coaching_disabled(monkeypatch):

    monkeypatch.setattr(
        settings,
        "COACH_ENABLED",
        False,
    )

    assert create_groq_client() is None