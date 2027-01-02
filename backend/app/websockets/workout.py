
import asyncio

from fastapi import (
    APIRouter,
    WebSocket,
    WebSocketDisconnect,
)

from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.logging import get_logger

from app.websockets.auth import (
    authenticate_websocket,
    validate_auth_context,
    WebSocketAuthError,
)

from app.websockets.connection_manager import (
    connection_manager,
    ConnectionLimitError,
)

from app.websockets.connection_monitor import (
    ConnectionMonitor,
)

from app.websockets.rate_limiter import MessageRateLimiter

from app.websockets.message_handler import handle_message

from app.websockets.utils import safe_close

from app.schemas.websocket import (
    AuthenticatedMessage,
    ErrorMessage,
    client_message_adapter,
    CoachPollMessage,
    WorkoutSetStartedMessage,
    WorkoutSessionDetectionMessage,
    WorkoutSessionStoppedMessage,
    WorkoutStartedMessage,
)

from app.websockets.coach_events import (
    CoachEventTracker,
)

from app.websockets.coach_dispatcher import (
    dispatch_coaching_events,
)

from app.websockets.coach_mailbox import (
    CoachMailbox,
    poll_coach_feedback,
)


router = APIRouter()

logger = get_logger(__name__)


@router.websocket("/ws/workout")
async def workout_websocket(
    websocket: WebSocket,
):

    # Reserve a slot before authentication.
    if not connection_manager.reserve_auth_slot():

        await safe_close(websocket, 1013)

        return

    try:

        context = await authenticate_websocket(
            websocket
        )

        if context is None:

            return

        try:

            connection = connection_manager.register(
                websocket=websocket,
                auth=context,
            )

        except ConnectionLimitError:

            await safe_close(websocket, 1013)

            return

    finally:

        connection_manager.release_auth_slot()

    monitor = ConnectionMonitor(context)

    rate_limiter = MessageRateLimiter()

    receive_task = None

    # AI Coach components: one instance per connection.
    coach_tracker = CoachEventTracker()

    coach_mailbox = CoachMailbox(
        max_items=settings.COACH_QUEUE_SIZE
    )

    coach_pipeline = getattr(
        websocket.app.state,
        "coach_pipeline",
        None,
    )

    logger.info(
        "WebSocket connected: user_id=%s, active=%s",
        connection.user_id,
        connection_manager.active_count,
    )

    try:

        await websocket.send_json(
            AuthenticatedMessage(
                user_id=connection.user_id
            ).model_dump(mode="json")
        )

        while True:

            # Check connection expiration.
            if (
                monitor.token_expired()
                or monitor.idle_expired()
            ):

                await safe_close(websocket, 1008)

                break

            # Periodic session revalidation.
            if monitor.session_recheck_due():

                await run_in_threadpool(
                    validate_auth_context,
                    context,
                )

                monitor.mark_rechecked()

                continue

            # Maintain one pending receive operation.
            if receive_task is None:

                receive_task = asyncio.create_task(
                    websocket.receive()
                )

            done, _ = await asyncio.wait(
                {receive_task},
                timeout=monitor.next_wait_seconds(),
            )

            # Check monitoring deadlines if no
            # incoming message was received.
            if not done:

                continue

            completed_task = receive_task

            receive_task = None

            incoming = completed_task.result()

            if incoming["type"] == "websocket.disconnect":

                break

            monitor.mark_activity()

            if monitor.token_expired():

                await safe_close(websocket, 1008)

                break

            if monitor.session_recheck_due():

                await run_in_threadpool(
                    validate_auth_context,
                    context,
                )

                monitor.mark_rechecked()

            # Apply per-connection rate limiting.
            if not rate_limiter.allow():

                response = ErrorMessage(
                    code="RATE_LIMIT_EXCEEDED",
                    message="Too many WebSocket messages",
                )

                await websocket.send_json(
                    response.model_dump(mode="json")
                )

                await safe_close(websocket, 1008)

                break

            # Only accept text messages.
            raw_message = incoming.get("text")

            if raw_message is None:

                await safe_close(websocket, 1003)

                break

            # Reject oversized messages.
            if (
                len(raw_message.encode("utf-8"))
                > settings.WS_MAX_MESSAGE_BYTES
            ):

                await safe_close(websocket, 1009)

                break

            # Validate incoming message schema.
            try:

                message = client_message_adapter.validate_json(
                    raw_message
                )

            except ValidationError:

                response = ErrorMessage(
                    code="INVALID_MESSAGE",
                    message="Invalid WebSocket message",
                )

                await websocket.send_json(
                    response.model_dump(mode="json")
                )

                continue

            # Handle coach feedback polling separately.
            if isinstance(message, CoachPollMessage):

                response = await poll_coach_feedback(
                    coach_mailbox,
                    connection.user_id,
                )

            else:

                # Dispatch normal workout messages.
                response = await handle_message(
                    connection,
                    message,
                )

                # Bind the AI Coach to the active persistent set.
                if isinstance(
                    response,
                    WorkoutSetStartedMessage,
                ):

                    state = connection.persistent_workout

                    if state is not None:

                        coach_mailbox.bind(
                            session_id=state.session_id,
                            set_id=state.set_id,
                            stream_token=state.stream_token,
                        )

                # Mark mailbox completed when workout finishes.
                elif isinstance(
                    response,
                    WorkoutSessionDetectionMessage,
                ):

                    if (
                        response.set_completed
                        or response.workout_completed
                    ):

                        coach_mailbox.mark_completed()

                # Invalidate coach context for new or stopped workouts.
                elif isinstance(
                    response,
                    (
                        WorkoutSessionStoppedMessage,
                        WorkoutStartedMessage,
                    ),
                ):

                    coach_mailbox.invalidate()

                    coach_tracker.reset()

                # Reset coach state when the persistent workout
                # becomes invalid.
                elif isinstance(response, ErrorMessage):

                    if response.code in (
                        "WORKOUT_NOT_FOUND",
                        "STALE_WORKOUT_STREAM",
                        "INVALID_WORKOUT_STATE",
                    ):

                        coach_mailbox.invalidate()

                        coach_tracker.reset()

                # Dispatch coaching events only when a workout
                # context is currently bound.
                if coach_mailbox.context is not None:

                    dispatch_coaching_events(
                        pipeline=coach_pipeline,
                        tracker=coach_tracker,
                        user_id=connection.user_id,
                        response=response,
                        deliver=coach_mailbox.delivery_callback(),
                    )

            # Do not return protected data after token expiration.
            if monitor.token_expired():

                await safe_close(websocket, 1008)

                break

            await websocket.send_json(
                response.model_dump(mode="json")
            )

    except WebSocketAuthError:

        await safe_close(websocket, 1008)

    except WebSocketDisconnect:

        pass

    except SQLAlchemyError:

        logger.error(
            "WebSocket session validation failed"
        )

        await safe_close(websocket, 1011)

    except Exception:

        logger.exception(
            "WebSocket processing failed"
        )

        await safe_close(websocket, 1011)

    finally:

        # Cancel pending async receive operation.
        if receive_task is not None:

            receive_task.cancel()

            await asyncio.gather(
                receive_task,
                return_exceptions=True,
            )

        # Release AI Coach state and active workout context.
        coach_mailbox.invalidate()

        coach_tracker.reset()

        # Release connection and workout state.
        connection_manager.unregister(
            connection.connection_id
        )

        logger.info(
            "WebSocket disconnected: user_id=%s, active=%s",
            connection.user_id,
            connection_manager.active_count,
        )
