import asyncio

from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from app.schemas.coach import CoachEvent

from app.services.coach_fallback import (
    build_fallback_feedback,
)

from app.services.coach_pipeline import CoachPipeline


@pytest.fixture
def coach_event():

    return CoachEvent(
        event_type="set_started",
        session_id=1,
        set_id=2,
        exercise_slug="squat",
        set_number=1,
        target_sets=3,
        sets_completed=0,
        completed_reps=0,
        target_reps=10,
    )


def test_submit_before_start(coach_event):

    service = Mock()

    pipeline = CoachPipeline(service)

    result = pipeline.submit(
        user_id=1,
        event=coach_event,
        deliver=Mock(),
    )

    assert result is False


def test_process_coaching_event(coach_event):

    async def run():

        feedback = build_fallback_feedback(coach_event)

        service = SimpleNamespace(
            process_event=AsyncMock(
                return_value=feedback
            )
        )

        received = []

        pipeline = CoachPipeline(
            service,
            worker_count=1,
        )

        pipeline.start()

        try:

            accepted = pipeline.submit(
                user_id=1,
                event=coach_event,
                deliver=received.append,
            )

            assert accepted is True

            await asyncio.wait_for(
                pipeline.wait_until_idle(),
                timeout=2,
            )

            assert len(received) == 1

            assert received[0] == feedback

        finally:

            await pipeline.close()

    asyncio.run(run())


def test_skipped_event_not_delivered(coach_event):

    async def run():

        service = SimpleNamespace(
            process_event=AsyncMock(
                return_value=None
            )
        )

        pipeline = CoachPipeline(
            service,
            worker_count=1,
        )

        callback = Mock()

        pipeline.start()

        try:

            pipeline.submit(
                user_id=1,
                event=coach_event,
                deliver=callback,
            )

            await asyncio.wait_for(
                pipeline.wait_until_idle(),
                timeout=2,
            )

            callback.assert_not_called()

        finally:

            await pipeline.close()

    asyncio.run(run())


def test_queue_capacity(coach_event):

    async def run():

        service = SimpleNamespace(
            process_event=AsyncMock(
                return_value=None
            )
        )

        pipeline = CoachPipeline(
            service,
            queue_size=1,
            worker_count=1,
        )

        pipeline.start()

        try:

            first = pipeline.submit(
                1,
                coach_event,
                Mock(),
            )

            second = pipeline.submit(
                1,
                coach_event,
                Mock(),
            )

            assert first is True

            assert second is False

        finally:

            await pipeline.close()

    asyncio.run(run())


def test_worker_survives_error(coach_event):

    async def run():

        feedback = build_fallback_feedback(coach_event)

        service = SimpleNamespace(
            process_event=AsyncMock(
                side_effect=[
                    RuntimeError("Simulated failure"),
                    feedback,
                ]
            )
        )

        received = []

        pipeline = CoachPipeline(
            service,
            worker_count=1,
        )

        pipeline.start()

        try:

            pipeline.submit(
                1,
                coach_event,
                received.append,
            )

            pipeline.submit(
                1,
                coach_event,
                received.append,
            )

            await asyncio.wait_for(
                pipeline.wait_until_idle(),
                timeout=2,
            )

            assert len(received) == 1

            assert service.process_event.await_count == 2

        finally:

            await pipeline.close()

    asyncio.run(run())


def test_submission_is_non_blocking(coach_event):

    async def run():

        started = asyncio.Event()

        release = asyncio.Event()

        async def slow_processing(**kwargs):

            started.set()

            await release.wait()

            return build_fallback_feedback(coach_event)

        service = SimpleNamespace(
            process_event=slow_processing
        )

        received = []

        pipeline = CoachPipeline(
            service,
            worker_count=1,
        )

        pipeline.start()

        try:

            accepted = pipeline.submit(
                1,
                coach_event,
                received.append,
            )

            assert accepted is True

            await asyncio.wait_for(
                started.wait(),
                timeout=2,
            )

            # The request is still processing.
            assert received == []

            # The main event loop remains available.
            release.set()

            await asyncio.wait_for(
                pipeline.wait_until_idle(),
                timeout=2,
            )

            assert len(received) == 1

        finally:

            await pipeline.close()

    asyncio.run(run())


def test_pipeline_shutdown(coach_event):

    async def run():

        service = SimpleNamespace(
            process_event=AsyncMock(
                return_value=None
            )
        )

        pipeline = CoachPipeline(
            service,
            worker_count=1,
        )

        pipeline.start()

        assert pipeline.is_running is True

        pipeline.submit(
            1,
            coach_event,
            Mock(),
        )

        await pipeline.close()

        assert pipeline.is_running is False

        assert pipeline.pending_count == 0

        assert pipeline.submit(
            1,
            coach_event,
            Mock(),
        ) is False

    asyncio.run(run())
def test_pipeline_persists_before_delivery(coach_event):

    async def run():

        feedback = build_fallback_feedback(coach_event)

        service = SimpleNamespace(
            process_event=AsyncMock(
                return_value=feedback
            )
        )

        operations = []

        def persist(user_id, result):

            operations.append("persist")

            return True

        def deliver(result):

            operations.append("deliver")

        pipeline = CoachPipeline(
            service,
            worker_count=1,
            persist_feedback=persist,
        )

        pipeline.start()

        try:

            pipeline.submit(
                1,
                coach_event,
                deliver,
            )

            await asyncio.wait_for(
                pipeline.wait_until_idle(),
                timeout=2,
            )

            assert operations == [
                "persist",
                "deliver",
            ]

        finally:

            await pipeline.close()

    asyncio.run(run())


def test_pipeline_skips_duplicate_feedback(coach_event):

    async def run():

        feedback = build_fallback_feedback(coach_event)

        service = SimpleNamespace(
            process_event=AsyncMock(
                return_value=feedback
            )
        )

        callback = Mock()

        persistence = Mock(return_value=False)

        pipeline = CoachPipeline(
            service,
            worker_count=1,
            persist_feedback=persistence,
        )

        pipeline.start()

        try:

            pipeline.submit(
                1,
                coach_event,
                callback,
            )

            await asyncio.wait_for(
                pipeline.wait_until_idle(),
                timeout=2,
            )

            persistence.assert_called_once_with(
                1,
                feedback,
            )

            callback.assert_not_called()

        finally:

            await pipeline.close()

    asyncio.run(run())


def test_pipeline_persistence_failure(coach_event):

    async def run():

        feedback = build_fallback_feedback(coach_event)

        service = SimpleNamespace(
            process_event=AsyncMock(
                return_value=feedback
            )
        )

        persistence = Mock(
            side_effect=RuntimeError(
                "Database unavailable"
            )
        )

        callback = Mock()

        pipeline = CoachPipeline(
            service,
            worker_count=1,
            persist_feedback=persistence,
        )

        pipeline.start()

        try:

            pipeline.submit(
                1,
                coach_event,
                callback,
            )

            await asyncio.wait_for(
                pipeline.wait_until_idle(),
                timeout=2,
            )

            assert pipeline.is_running is True

            callback.assert_not_called()

        finally:

            await pipeline.close()

    asyncio.run(run())