from unittest.mock import Mock

import pytest

from redis.exceptions import ConnectionError

from app.core.config import settings

from app.schemas.workout import WorkoutProgressResponse

from app.services.workout_cache import (
    build_cache_key,
    cache_workout_progress,
    get_cached_workout_progress,
)


@pytest.fixture
def progress():

    return WorkoutProgressResponse(
        session_id=10,
        exercise_slug="squat",
        status="active",
        target_sets=3,
        sets_completed=1,
        current_set_number=2,
        current_set_reps=5,
        reps_per_set=10,
        total_reps=15,
        progress_percent=50.0,
    )


def test_cache_workout_progress(
    monkeypatch,
    progress,
):

    redis_client = Mock()

    monkeypatch.setattr(
        "app.services.workout_cache.get_redis",
        lambda: redis_client,
    )

    result = cache_workout_progress(
        user_id=1,
        stream_token="test-stream",
        progress=progress,
    )

    assert result is True

    redis_client.set.assert_called_once_with(
        name=(
            "fittrack:workout:1:10:"
            "test-stream:progress"
        ),
        value=progress.model_dump_json(),
        ex=settings.REDIS_WORKOUT_TTL_SECONDS,
    )


def test_read_cached_progress(
    monkeypatch,
    progress,
):

    redis_client = Mock()

    redis_client.get.return_value = (
        progress.model_dump_json()
    )

    monkeypatch.setattr(
        "app.services.workout_cache.get_redis",
        lambda: redis_client,
    )

    result = get_cached_workout_progress(
        user_id=1,
        session_id=10,
        stream_token="test-stream",
    )

    assert result is not None

    assert result.total_reps == 15

    assert result.progress_percent == 50.0


def test_redis_write_failure(
    monkeypatch,
    progress,
):

    redis_client = Mock()

    redis_client.set.side_effect = ConnectionError(
        "Redis unavailable"
    )

    monkeypatch.setattr(
        "app.services.workout_cache.get_redis",
        lambda: redis_client,
    )

    result = cache_workout_progress(
        user_id=1,
        stream_token="test-stream",
        progress=progress,
    )

    assert result is False


def test_redis_read_failure(monkeypatch):

    redis_client = Mock()

    redis_client.get.side_effect = ConnectionError(
        "Redis unavailable"
    )

    monkeypatch.setattr(
        "app.services.workout_cache.get_redis",
        lambda: redis_client,
    )

    result = get_cached_workout_progress(
        user_id=1,
        session_id=10,
        stream_token="test-stream",
    )

    assert result is None


def test_invalid_cached_data(monkeypatch):

    redis_client = Mock()

    redis_client.get.return_value = "invalid-json"

    monkeypatch.setattr(
        "app.services.workout_cache.get_redis",
        lambda: redis_client,
    )

    result = get_cached_workout_progress(
        user_id=1,
        session_id=10,
        stream_token="test-stream",
    )

    assert result is None


def test_stream_cache_isolation():

    old_key = build_cache_key(
        user_id=1,
        session_id=10,
        stream_token="old-stream",
    )

    new_key = build_cache_key(
        user_id=1,
        session_id=10,
        stream_token="new-stream",
    )

    assert old_key != new_key