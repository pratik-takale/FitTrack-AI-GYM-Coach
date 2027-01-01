
import asyncio

from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID

from fastapi import WebSocket, WebSocketDisconnect

from jwt.exceptions import InvalidTokenError
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.security import decode_access_token
from app.core.logging import get_logger

from app.db.session import SessionLocal

from app.repositories import (
    user_repository,
    auth_session_repository,
)

from app.schemas.websocket import AuthMessage


logger = get_logger(__name__)


class WebSocketAuthError(Exception):
    pass


@dataclass(frozen=True)
class WebSocketAuthContext:

    user_id: int

    session_id: UUID

    token_expires_at: datetime


def validate_auth_context(
    context: WebSocketAuthContext,
) -> None:

    now = datetime.now(timezone.utc)

    if context.token_expires_at <= now:

        raise WebSocketAuthError(
            "Authentication expired"
        )

    with SessionLocal() as db:

        session = auth_session_repository.get_session_by_id(
            db,
            context.session_id,
        )

        if (
            session is None
            or session.user_id != context.user_id
            or session.revoked_at is not None
            or session.expires_at <= now
        ):

            raise WebSocketAuthError(
                "Invalid authentication session"
            )

        user = user_repository.get_user_by_id(
            db,
            context.user_id,
        )

        if user is None or not user.is_active:

            raise WebSocketAuthError(
                "Invalid user"
            )


def validate_ws_token(
    token: str,
) -> WebSocketAuthContext:

    try:

        payload = decode_access_token(token)

        user_id = int(payload["sub"])

        session_id = UUID(str(payload["sid"]))

        expires_at = datetime.fromtimestamp(
            payload["exp"],
            tz=timezone.utc,
        )

        if not 1 <= user_id <= 2147483647:

            raise WebSocketAuthError(
                "Invalid user ID"
            )

    except (
        InvalidTokenError,
        ValueError,
        TypeError,
        KeyError,
        OverflowError,
        OSError,
    ) as exc:

        raise WebSocketAuthError(
            "Invalid access token"
        ) from exc

    context = WebSocketAuthContext(
        user_id=user_id,
        session_id=session_id,
        token_expires_at=expires_at,
    )

    validate_auth_context(context)

    return context


async def authenticate_websocket(
    websocket: WebSocket,
) -> WebSocketAuthContext | None:

    origin = websocket.headers.get("origin")

    if origin not in settings.WS_ALLOWED_ORIGINS:

        await websocket.close(code=1008)

        return None

    await websocket.accept()

    try:

        message = await asyncio.wait_for(
            websocket.receive(),
            timeout=settings.WS_AUTH_TIMEOUT_SECONDS,
        )

        if message["type"] == "websocket.disconnect":

            return None

        raw_message = message.get("text")

        if raw_message is None:

            await websocket.close(code=1003)

            return None

        if (
            len(raw_message.encode("utf-8"))
            > settings.WS_MAX_MESSAGE_BYTES
        ):

            await websocket.close(code=1009)

            return None

        auth_message = AuthMessage.model_validate_json(
            raw_message
        )

        context = await run_in_threadpool(
            validate_ws_token,
            auth_message.access_token.get_secret_value(),
        )

        return context

    except (
        asyncio.TimeoutError,
        ValidationError,
        WebSocketAuthError,
    ):

        await websocket.close(code=1008)

        return None

    except SQLAlchemyError:

        logger.error(
            "Database error during WebSocket authentication"
        )

        await websocket.close(code=1011)

        return None

    except WebSocketDisconnect:

        return None
