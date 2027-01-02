import asyncio

from app.core.logging import get_logger

from app.schemas.coach import (
    CoachEvent,
    CoachEventType,
    CoachFeedbackResponse,
)

from app.services.coach_llm import (
    CoachLLMService,
    CoachGenerationError,
)

from app.services.coach_fallback import (
    build_fallback_feedback,
)

from app.services.coach_admission import (
    CoachAdmission,
    admit_coach_event,
)


logger = get_logger(__name__)


LOCAL_COACH_EVENTS = {
    CoachEventType.FORM_ISSUE,
    CoachEventType.NO_POSE_DETECTED,
}


class CoachService:

    def __init__(
        self,
        llm_service: CoachLLMService | None = None,
    ):

        self.llm_service = llm_service

    async def generate_feedback(
        self,
        event: CoachEvent,
    ) -> CoachFeedbackResponse:

        # Use deterministic feedback for form issues
        # and missing poses.
        if event.event_type in LOCAL_COACH_EVENTS:

            return build_fallback_feedback(event)

        # Use fallback feedback when Groq is unavailable.
        if self.llm_service is None:

            return build_fallback_feedback(event)

        try:

            return await self.llm_service.generate_feedback(
                event
            )

        except CoachGenerationError as exc:

            logger.warning(
                "Using fallback coaching: reason=%s",
                exc.reason,
            )

            return build_fallback_feedback(event)

    async def process_event(
        self,
        user_id: int,
        event: CoachEvent,
    ) -> CoachFeedbackResponse | None:

        admission = await asyncio.to_thread(
            admit_coach_event,
            user_id,
            event,
        )

        if admission == CoachAdmission.SKIP:

            return None

        if admission == CoachAdmission.LOCAL_ONLY:

            return build_fallback_feedback(event)

        return await self.generate_feedback(event)