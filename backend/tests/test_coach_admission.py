from uuid import uuid4
from unittest.mock import Mock

import pytest

from redis.exceptions import ConnectionError

from app.core.config import settings
from app.db.redis import get_redis

from app.schemas.coach import CoachEvent

from app.services.coach_admission import (
    CoachAdmission,
    build_event_key,
    build_cooldown_key,
    admit_coach_event,
)


def make_event(
    event_type="set_started",
):

    return CoachEvent(
        event_type=event_type,
        session_id=1,
        set_id=2,
        exercise_slug="squat",
        set_number=1,
        target_sets=3,
        sets_completed=0,
        completed_reps=0,
        target_reps=10,
        issue_code=(
            "TORSO_TILT_CHANGE"
            if event_type == "form_issue"
            else None
        ),
    )


def test_milestone_event_key_stability():

    first = make_event()

    second = make_event()

    assert first.event_id != second.event_id

    assert (
        build_event_key(1, first)
        == build_event_key(1, second)
    )


def test_recurring_event_key_isolation():

    first = make_event("form_issue")

    second = make_event("form_issue")

    assert (
        build_event_key(1, first)
        != build_event_key(1, second)
    )


def test_user_cooldown_isolation():

    event = make_event()

    assert (
        build_cooldown_key(1, event)
        != build_cooldown_key(2, event)
    )


@pytest.mark.parametrize(
    "redis_result, expected",
    [
        (0, CoachAdmission.SKIP),
        (1, CoachAdmission.LOCAL_ONLY),
        (2, CoachAdmission.ALLOW_LLM),
    ],
)
def test_admission_result(
    monkeypatch,
    redis_result,
    expected,
):

    redis_client = Mock()

    redis_client.eval.return_value = redis_result

    monkeypatch.setattr(
        "app.services.coach_admission.get_redis",
        lambda: redis_client,
    )

    result = admit_coach_event(
        1,
        make_event(),
    )

    assert result == expected


@pytest.mark.parametrize(
    "event_type, expected",
    [
        ("set_started", CoachAdmission.LOCAL_ONLY),
        ("form_issue", CoachAdmission.SKIP),
    ],
)
def test_redis_unavailable(
    monkeypatch,
    event_type,
    expected,
):

    redis_client = Mock()

    redis_client.eval.side_effect = ConnectionError(
        "Redis unavailable"
    )

    monkeypatch.setattr(
        "app.services.coach_admission.get_redis",
        lambda: redis_client,
    )

    result = admit_coach_event(
        1,
        make_event(event_type),
    )

    assert result == expected


def test_real_redis_admission(monkeypatch):

    redis_client = get_redis()

    assert (
        redis_client.connection_pool.connection_kwargs.get(
            "db", 0
        )
        == 1
    ), "Redis integration test requires database 1"

    monkeypatch.setattr(
        settings,
        "COACH_COOLDOWN_SECONDS",
        60,
    )

    user_id = uuid4().int

    try:

        event = make_event("workout_started")

        assert (
            admit_coach_event(user_id, event)
            == CoachAdmission.ALLOW_LLM
        )

        assert (
            admit_coach_event(user_id, event)
            == CoachAdmission.SKIP
        )

        next_event = make_event("set_started")

        assert (
            admit_coach_event(user_id, next_event)
            == CoachAdmission.LOCAL_ONLY
        )

        form_event = make_event("form_issue")

        assert (
            admit_coach_event(user_id, form_event)
            == CoachAdmission.LOCAL_ONLY
        )

        another_form_event = make_event("form_issue")

        assert (
            admit_coach_event(user_id, another_form_event)
            == CoachAdmission.SKIP
        )

    finally:

        prefix = (
            f"fittrack:coach:{{{user_id}}}:*"
        )

        keys = list(
            redis_client.scan_iter(match=prefix)
        )

        if keys:

            redis_client.delete(*keys)