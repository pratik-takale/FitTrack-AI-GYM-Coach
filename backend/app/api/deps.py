
from datetime import datetime, timezone
from uuid import UUID

from fastapi import Depends, HTTPException
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models import User, AuthSession
from app.repositories import (
    user_repository,
    auth_session_repository,
)


bearer_scheme = HTTPBearer(auto_error=False)


def authentication_error():
    return HTTPException(
        status_code=401,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_session(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: Session = Depends(get_db),
) -> AuthSession:

    if credentials is None:
        raise authentication_error()

    try:
        payload = decode_access_token(
            credentials.credentials
        )

        user_id = int(payload["sub"])
        session_id = UUID(str(payload["sid"]))

        if not 1 <= user_id <= 2147483647:
            raise authentication_error()

    except (
        InvalidTokenError,
        ValueError,
        KeyError,
        TypeError,
    ):
        raise authentication_error()

    session = auth_session_repository.get_session_by_id(
        db, session_id
    )

    if (
        session is None
        or session.user_id != user_id
        or session.revoked_at is not None
        or session.expires_at <= datetime.now(timezone.utc)
    ):
        raise authentication_error()

    return session


def get_current_user(
    session: AuthSession = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> User:

    user = user_repository.get_user_by_id(
        db, session.user_id
    )

    if user is None or not user.is_active:
        raise authentication_error()

    return user
