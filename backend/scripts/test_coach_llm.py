import asyncio

from app.schemas.coach import CoachEvent

from app.services.groq_client import create_groq_client

from app.services.coach_llm import (
    CoachLLMService,
    CoachGenerationError,
)


async def main():

    client = create_groq_client()

    if client is None:

        raise RuntimeError(
            "Groq client is unavailable"
        )

    event = CoachEvent(
        event_type="form_issue",
        session_id=1,
        set_id=1,
        exercise_slug="biceps_curl",
        set_number=1,
        target_sets=3,
        sets_completed=0,
        completed_reps=5,
        target_reps=10,
        issue_code="UPPER_ARM_DRIFT",
    )

    async with client:

        service = CoachLLMService(client)

        try:

            response = await service.generate_feedback(
                event
            )

        except CoachGenerationError as exc:

            print("Coaching request failed:", exc.reason)

            raise SystemExit(1)

        print(response.model_dump_json(indent=2))


if __name__ == "__main__":

    asyncio.run(main())