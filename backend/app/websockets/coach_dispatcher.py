from pydantic import ValidationError

from app.core.logging import get_logger

from app.services.coach_pipeline import (
    CoachPipeline,
    FeedbackCallback,
)

from app.websockets.coach_events import (
    CoachEventTracker,
)


logger = get_logger(__name__)


def dispatch_coaching_events(
    pipeline: CoachPipeline | None,
    tracker: CoachEventTracker,
    user_id: int,
    response,
    deliver: FeedbackCallback,
) -> int:

    if pipeline is None:

        return 0

    try:

        events = tracker.events_for(response)

    except ValidationError:

        logger.warning(
            "Invalid workout context for coaching"
        )

        return 0

    submitted_count = 0

    for event in events:

        accepted = pipeline.submit(
            user_id=user_id,
            event=event,
            deliver=deliver,
        )

        if accepted:

            submitted_count += 1

    return submitted_count