from enum import IntEnum

from redis.exceptions import RedisError

from app.core.config import settings
from app.core.logging import get_logger

from app.db.redis import get_redis

from app.schemas.coach import (
    CoachEvent,
    CoachEventType,
)


logger = get_logger(__name__)


class CoachAdmission(IntEnum):

    SKIP = 0

    LOCAL_ONLY = 1

    ALLOW_LLM = 2


LOCAL_EVENTS = {
    CoachEventType.FORM_ISSUE,
    CoachEventType.NO_POSE_DETECTED,
}


ADMISSION_SCRIPT = """
local event_key = KEYS[1]
local cooldown_key = KEYS[2]

local event_ttl = tonumber(ARGV[1])
local cooldown_ttl = tonumber(ARGV[2])
local mode = ARGV[3]

local event_claimed = redis.call(
    'SET',
    event_key,
    '1',
    'NX',
    'EX',
    event_ttl
)

if not event_claimed then
    return 0
end

local cooldown_claimed = redis.call(
    'SET',
    cooldown_key,
    '1',
    'NX',
    'EX',
    cooldown_ttl
)

if mode == 'local' then

    if cooldown_claimed then
        return 1
    end

    return 0

end

if cooldown_claimed then
    return 2
end

return 1
"""


def build_event_key(
    user_id: int,
    event: CoachEvent,
) -> str:

    prefix = (
        f"fittrack:coach:{{{user_id}}}"
    )

    if event.event_type in (
        CoachEventType.WORKOUT_STARTED,
        CoachEventType.WORKOUT_COMPLETED,
    ):

        identity = (
            f"{event.session_id}:"
            f"{event.event_type.value}"
        )

    elif event.event_type in (
        CoachEventType.SET_STARTED,
        CoachEventType.SET_COMPLETED,
    ):

        identity = (
            f"{event.session_id}:"
            f"{event.set_id}:"
            f"{event.event_type.value}"
        )

    else:

        identity = str(event.event_id)

    return f"{prefix}:event:{identity}"


def build_cooldown_key(
    user_id: int,
    event: CoachEvent,
) -> str:

    category = (
        "local"
        if event.event_type in LOCAL_EVENTS
        else "llm"
    )

    return (
        f"fittrack:coach:{{{user_id}}}:"
        f"cooldown:{category}"
    )


def admit_coach_event(
    user_id: int,
    event: CoachEvent,
) -> CoachAdmission:

    event_key = build_event_key(
        user_id,
        event,
    )

    cooldown_key = build_cooldown_key(
        user_id,
        event,
    )

    mode = (
        "local"
        if event.event_type in LOCAL_EVENTS
        else "llm"
    )

    try:

        result = get_redis().eval(
            ADMISSION_SCRIPT,
            2,
            event_key,
            cooldown_key,
            settings.COACH_EVENT_TTL_SECONDS,
            settings.COACH_COOLDOWN_SECONDS,
            mode,
        )

        return CoachAdmission(int(result))

    except RedisError:

        logger.warning(
            "Redis coaching admission unavailable"
        )

        if event.event_type in LOCAL_EVENTS:

            return CoachAdmission.SKIP

        return CoachAdmission.LOCAL_ONLY