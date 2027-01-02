import asyncio

from dataclasses import dataclass
from typing import Callable

from app.core.config import settings
from app.core.logging import get_logger

from app.schemas.coach import (
    CoachEvent,
    CoachFeedbackResponse,
)

from app.services.coach_service import CoachService


logger = get_logger(__name__)


FeedbackCallback = Callable[
    [CoachFeedbackResponse],
    None,
]

FeedbackPersistence = Callable[
    [int, CoachFeedbackResponse],
    bool,
]


@dataclass(frozen=True)
class CoachJob:

    user_id: int

    event: CoachEvent

    deliver: FeedbackCallback


class CoachPipeline:

    def __init__(
        self,
        coach_service: CoachService,
        queue_size: int = settings.COACH_QUEUE_SIZE,
        worker_count: int = settings.COACH_WORKER_COUNT,
        persist_feedback: FeedbackPersistence | None = None,
    ):

        if queue_size < 1 or worker_count < 1:

            raise ValueError(
                "Queue size and worker count must be positive"
            )

        self.coach_service = coach_service

        self.worker_count = worker_count

        self.persist_feedback = persist_feedback

        self._queue: asyncio.Queue[CoachJob] = (
            asyncio.Queue(maxsize=queue_size)
        )

        self._workers: list[asyncio.Task] = []

        self._running = False

    @property
    def is_running(self) -> bool:

        return self._running

    @property
    def pending_count(self) -> int:

        return self._queue.qsize()

    def start(self) -> None:

        if self._running:

            return

        loop = asyncio.get_running_loop()

        self._running = True

        self._workers = [
            loop.create_task(
                self._worker(index + 1),
                name=f"coach-worker-{index + 1}",
            )
            for index in range(self.worker_count)
        ]

        logger.info(
            "Coach pipeline started: workers=%s",
            self.worker_count,
        )

    def submit(
        self,
        user_id: int,
        event: CoachEvent,
        deliver: FeedbackCallback,
    ) -> bool:

        if not self._running:

            return False

        job = CoachJob(
            user_id=user_id,
            event=event,
            deliver=deliver,
        )

        try:

            self._queue.put_nowait(job)

            return True

        except asyncio.QueueFull:

            logger.debug(
                "Coach queue full; event skipped"
            )

            return False

    async def _worker(
        self,
        worker_id: int,
    ) -> None:

        while True:

            job = await self._queue.get()

            try:

                feedback = (
                    await self.coach_service.process_event(
                        user_id=job.user_id,
                        event=job.event,
                    )
                )

                if feedback is not None:

                    # Save feedback before delivery.
                    if self.persist_feedback is not None:

                        saved = await asyncio.to_thread(
                            self.persist_feedback,
                            job.user_id,
                            feedback,
                        )

                        if not saved:

                            continue

                    job.deliver(feedback)

            except Exception as exc:

                logger.error(
                    "Coach worker %s failed: %s",
                    worker_id,
                    type(exc).__name__,
                )

            finally:

                self._queue.task_done()

    async def wait_until_idle(self) -> None:

        await self._queue.join()

    async def close(self) -> None:

        self._running = False

        for worker in self._workers:

            worker.cancel()

        await asyncio.gather(
            *self._workers,
            return_exceptions=True,
        )

        self._workers.clear()

        # Discard pending jobs during shutdown.
        while True:

            try:

                self._queue.get_nowait()

            except asyncio.QueueEmpty:

                break

            else:

                self._queue.task_done()

        logger.info(
            "Coach pipeline stopped"
        )