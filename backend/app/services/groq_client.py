from groq import AsyncGroq

from app.core.config import settings
from app.core.logging import get_logger


logger = get_logger(__name__)


def create_groq_client() -> AsyncGroq | None:

    if not settings.COACH_ENABLED:

        return None

    if (
        settings.GROQ_API_KEY is None
        or not settings.GROQ_API_KEY.get_secret_value()
    ):

        logger.warning(
            "AI coaching enabled but Groq API key is missing"
        )

        return None

    return AsyncGroq(
        api_key=settings.GROQ_API_KEY.get_secret_value(),
        timeout=settings.GROQ_TIMEOUT_SECONDS,
        max_retries=settings.GROQ_MAX_RETRIES,
    )