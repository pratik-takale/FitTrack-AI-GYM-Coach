import asyncio

from groq import (
    AsyncGroq,
    APIError,
    APITimeoutError,
)

from pydantic import ValidationError

from app.core.config import settings
from app.core.logging import get_logger

from app.prompts.coach_prompt import build_coach_messages

from app.schemas.coach import (
    CoachEvent,
    CoachGeneratedText,
    CoachFeedbackResponse,
)


logger = get_logger(__name__)


class CoachGenerationError(Exception):

    def __init__(self, reason: str):

        self.reason = reason

        super().__init__(reason)


class CoachLLMService:

    def __init__(self, client: AsyncGroq):

        self.client = client

        self.model = settings.GROQ_MODEL

    async def generate_feedback(
        self,
        event: CoachEvent,
    ) -> CoachFeedbackResponse:

        messages = build_coach_messages(event)

        request_options = {
            "response_format": {
                "type": "json_object",
            },
        }

        if self.model in (
            "openai/gpt-oss-20b",
            "openai/gpt-oss-120b",
        ):

            request_options = {
                "reasoning_effort": "low",
                "response_format": {
                    "type": "json_schema",
                    "json_schema": {
                        "name": "coach_feedback",
                        "strict": True,
                        "schema": {
                            "type": "object",
                            "properties": {
                                "message": {
                                    "type": "string"
                                }
                            },
                            "required": ["message"],
                            "additionalProperties": False,
                        },
                    },
                },
            }

        try:

            async with asyncio.timeout(
                settings.GROQ_TIMEOUT_SECONDS
            ):

                response = (
                    await self.client.chat.completions.create(
                        model=self.model,
                        messages=messages,
                        temperature=settings.COACH_TEMPERATURE,
                        max_completion_tokens=(
                            settings.COACH_MAX_COMPLETION_TOKENS
                        ),
                        **request_options,
                    )
                )

        except (TimeoutError, APITimeoutError) as exc:

            logger.warning("AI coaching request timed out")

            raise CoachGenerationError(
                "timeout"
            ) from exc

        except APIError as exc:

            logger.warning(
                "Groq API request failed: %s",
                type(exc).__name__,
            )

            raise CoachGenerationError(
                "provider_error"
            ) from exc

        if not response.choices:

            raise CoachGenerationError(
                "empty_response"
            )

        choice = response.choices[0]

        if choice.finish_reason != "stop":

            raise CoachGenerationError(
                "incomplete_response"
            )

        if getattr(choice.message, "refusal", None):

            raise CoachGenerationError(
                "refused_response"
            )

        content = choice.message.content

        if not content or not content.strip():

            raise CoachGenerationError(
                "empty_response"
            )

        try:

            feedback = CoachGeneratedText.model_validate_json(
                content
            )

        except ValidationError as exc:

            logger.warning(
                "Invalid AI coaching response"
            )

            raise CoachGenerationError(
                "invalid_response"
            ) from exc

        return CoachFeedbackResponse(
            event_id=event.event_id,
            session_id=event.session_id,
            set_id=event.set_id,
            event_type=event.event_type,
            message=feedback.message,
            source="llm",
            model_name=self.model,
        )