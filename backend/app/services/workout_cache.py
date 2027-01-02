from pydantic import ValidationError
from redis.exceptions import RedisError

from app.core.config import settings
from app.core.logging import get_logger

from app.db.redis import get_redis

from app.schemas.workout import WorkoutProgressResponse


logger = get_logger(__name__)


def build_cache_key(
    user_id: int,
    session_id: int,
    stream_token: str,
) -> str:

    return (
        f"fittrack:workout:{user_id}:"
        f"{session_id}:{stream_token}:progress"
    )


def cache_workout_progress(
    user_id: int,
    stream_token: str,
    progress: WorkoutProgressResponse,
) -> bool:

    key = build_cache_key(
        user_id=user_id,
        session_id=progress.session_id,
        stream_token=stream_token,
    )

    try:

        get_redis().set(
            name=key,
            value=progress.model_dump_json(),
            ex=settings.REDIS_WORKOUT_TTL_SECONDS,
        )

        return True

    except RedisError:

        logger.warning(
            "Unable to cache workout progress: session_id=%s",
            progress.session_id,
        )

        return False


def get_cached_workout_progress(
    user_id: int,
    session_id: int,
    stream_token: str,
) -> WorkoutProgressResponse | None:

    key = build_cache_key(
        user_id=user_id,
        session_id=session_id,
        stream_token=stream_token,
    )

    try:

        data = get_redis().get(key)

        if data is None:
            return None

        progress = (
            WorkoutProgressResponse.model_validate_json(data)
        )

        if progress.session_id != session_id:
            return None

        return progress

    except (RedisError, ValidationError):

        logger.warning(
            "Unable to read cached workout: session_id=%s",
            session_id,
        )

        return None