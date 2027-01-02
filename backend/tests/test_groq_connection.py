import asyncio

from groq import AsyncGroq

from app.core.config import settings


async def main():

    if (
        settings.GROQ_API_KEY is None
        or not settings.GROQ_API_KEY.get_secret_value()
    ):

        raise RuntimeError(
            "GROQ_API_KEY is missing"
        )

    async with AsyncGroq(
        api_key=settings.GROQ_API_KEY.get_secret_value(),
        timeout=settings.GROQ_TIMEOUT_SECONDS,
        max_retries=settings.GROQ_MAX_RETRIES,
    ) as client:

        async with asyncio.timeout(10):

            response = await client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are FitTrack AI Coach. "
                            "Respond with one short sentence."
                        ),
                    },
                    {
                        "role": "user",
                        "content": (
                            "Give a short motivational message "
                            "for starting a workout."
                        ),
                    },
                ],
                temperature=settings.COACH_TEMPERATURE,
                max_completion_tokens=(
                    settings.COACH_MAX_COMPLETION_TOKENS
                ),
            )

        feedback = response.choices[0].message.content

        if not feedback or not feedback.strip():

            raise RuntimeError(
                "Groq returned an empty response"
            )

        print("Groq connected successfully")
        print("Model:", settings.GROQ_MODEL)
        print("AI Coach:", feedback)


if __name__ == "__main__":

    asyncio.run(main())