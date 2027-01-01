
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

            # Dispatch to the message handler.
            response = await handle_message(
                connection,
                message,
            )

            # Do not return protected data
            # after access token expiration.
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

    except Exception as exc:

        logger.error(
            "WebSocket processing failed: %s",
            type(exc).__name__,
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

        # Release connection and workout state.
        connection_manager.unregister(
            connection.connection_id
        )

        logger.info(
            "WebSocket disconnected: user_id=%s, active=%s",
            connection.user_id,
            connection_manager.active_count,
        )
