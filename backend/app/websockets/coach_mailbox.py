from collections import deque
from dataclasses import dataclass

from sqlalchemy.exc import SQLAlchemyError

from starlette.concurrency import run_in_threadpool

from app.core.logging import get_logger

from app.db.session import SessionLocal

from app.repositories import workout_repository

from app.schemas.coach import (
    CoachEventType,
    CoachFeedbackResponse,
)

from app.schemas.websocket import CoachFeedbackBatchMessage

logger = get_logger(__name__)

@dataclass(frozen=True)
class CoachDeliveryContext:

    session_id: int

    set_id: int

    stream_token: str

class CoachMailbox:

    def __init__(self, max_items: int = 4):

        self.context: CoachDeliveryContext | None = None

        self._items: deque[CoachFeedbackResponse] = deque(
            maxlen=max_items
        )

        self._generation = 0

        self._completed = False

    @property
    def has_pending(self) -> bool:

        return bool(self._items)

    def bind(
        self,
        session_id: int,
        set_id: int,
        stream_token: str,
    ) -> None:

        self.invalidate()

        self.context = CoachDeliveryContext(
            session_id=session_id,
            set_id=set_id,
            stream_token=stream_token,
        )

    def invalidate(self) -> None:

        self._generation += 1

        self.context = None

        self._items.clear()

        self._completed = False

    def mark_completed(self) -> None:

        self._completed = True

        # Discard coaching cues from the unfinished set.
        self._items.clear()

    def delivery_callback(self):

        generation = self._generation

        def deliver(feedback: CoachFeedbackResponse):

            if generation != self._generation:

                return

            context = self.context

            if context is None:

                return

            if (
                feedback.session_id != context.session_id
                or feedback.set_id != context.set_id
            ):

                return

            if self._completed:

                if feedback.event_type not in (
                    CoachEventType.SET_COMPLETED,
                    CoachEventType.WORKOUT_COMPLETED,
                ):

                    return

            self._items.append(feedback)

        return deliver

    def drain(self) -> list[CoachFeedbackResponse]:

        items = list(self._items)

        self._items.clear()

        return items

def validate_delivery_context(
    user_id: int,
    context: CoachDeliveryContext,
) -> bool:

    with SessionLocal() as db:

        session = workout_repository.get_owned_session(
            db=db,
            session_id=context.session_id,
            user_id=user_id,
        )

        if session is None:

            return False

        if session.stream_token != context.stream_token:

            return False

        if session.status not in (
            "active",
            "completed",
        ):

            return False

        return any(
            item.id == context.set_id
            and item.status in ("active", "completed")
            for item in session.workout_sets
        )

async def poll_coach_feedback(
    mailbox: CoachMailbox,
    user_id: int,
) -> CoachFeedbackBatchMessage:

    if (
        mailbox.context is None
        or not mailbox.has_pending
    ):

        return CoachFeedbackBatchMessage()

    try:

        valid = await run_in_threadpool(
            validate_delivery_context,
            user_id,
            mailbox.context,
        )

    except SQLAlchemyError:

        logger.warning(
            "Unable to validate coaching delivery"
        )

        return CoachFeedbackBatchMessage()

    if not valid:

        mailbox.invalidate()

        return CoachFeedbackBatchMessage()

    return CoachFeedbackBatchMessage(
        items=mailbox.drain()
    )