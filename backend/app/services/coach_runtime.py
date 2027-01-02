from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.core.logging import get_logger

from app.services.groq_client import create_groq_client

from app.services.coach_llm import CoachLLMService

from app.services.coach_service import CoachService

from app.services.coach_pipeline import CoachPipeline

from app.services.coach_feedback_service import (
    persist_coach_feedback,
)


logger = get_logger(__name__)


@asynccontextmanager
async def coach_runtime(app: FastAPI):

    app.state.coach_pipeline = None

    # Keep automated tests independent of the live LLM.
    if settings.APP_ENV == "testing":

        logger.info(
            "Automatic AI coaching runtime disabled in tests"
        )

        yield

        return

    if not settings.COACH_ENABLED:

        logger.info("AI coaching is disabled")

        yield

        return

    client = None

    pipeline = None

    try:

        try:

            client = create_groq_client()

        except Exception as exc:

            logger.warning(
                "Groq client initialization failed: %s",
                type(exc).__name__,
            )

        llm_service = (
            CoachLLMService(client)
            if client is not None
            else None
        )

        coach_service = CoachService(
            llm_service=llm_service
        )

        pipeline = CoachPipeline(
            coach_service=coach_service,
            queue_size=settings.COACH_QUEUE_SIZE,
            worker_count=settings.COACH_WORKER_COUNT,
            persist_feedback=persist_coach_feedback,
        )

        pipeline.start()

        app.state.coach_pipeline = pipeline

        logger.info(
            "AI coaching runtime initialized"
        )

        yield

    finally:

        app.state.coach_pipeline = None

        try:

            if pipeline is not None:

                await pipeline.close()

        finally:

            if client is not None:

                await client.close()

        logger.info(
            "AI coaching runtime stopped"
        )