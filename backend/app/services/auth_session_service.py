
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_refresh_token,
)
from app.models import AuthSession
from app.repositories import (
    auth_session_repository,
    user_repository,
)
from app.schemas.auth import TokenResponse
from uuid import UUID

class InvalidRefreshTokenError(Exception):
    pass


def _issue_tokens(
    db: Session,
    session: AuthSession,
) -> TokenResponse:

    refresh_token = generate_refresh_token()

    auth_session_repository.create_refresh_token(
        db=db,
        session_id=session.id,
        token_hash=hash_refresh_token(refresh_token),
    )

    access_token = create_access_token(
        user_id=session.user_id,
        session_id=session.id,
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


def start_session(
    db: Session,
    user_id: int,
) -> TokenResponse:

    expires_at = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )

    session = auth_session_repository.create_session(
        db=db,
        user_id=user_id,
        expires_at=expires_at,
    )

    tokens = _issue_tokens(db, session)

    db.commit()

    return tokens


def rotate_refresh_token(
    db: Session,
    raw_token: str,
) -> TokenResponse:

    token_hash = hash_refresh_token(raw_token)

    session_id = (
        auth_session_repository.get_session_id_by_token_hash(
            db, token_hash
        )
    )

    if session_id is None:
        raise InvalidRefreshTokenError(
            "Invalid or expired refresh token"
        )

    session = auth_session_repository.lock_session(
        db, session_id
    )

    now = datetime.now(timezone.utc)

    if (
        session is None
        or session.revoked_at is not None
        or session.expires_at <= now
    ):
        raise InvalidRefreshTokenError(
            "Invalid or expired refresh token"
        )

    token = auth_session_repository.get_token_by_hash(
        db, token_hash
    )

    if token is None:
        raise InvalidRefreshTokenError(
            "Invalid or expired refresh token"
        )

    # Refresh token reuse detection
    if token.used_at is not None:
        session.revoked_at = now

        db.commit()

        raise InvalidRefreshTokenError(
            "Invalid or expired refresh token"
        )

    user = user_repository.get_user_by_id(
        db, session.user_id
    )

    if user is None or not user.is_active:
        raise InvalidRefreshTokenError(
            "Invalid or expired refresh token"
        )

    # Invalidate the previous refresh token
    token.used_at = now

    # Generate replacement tokens
    tokens = _issue_tokens(db, session)

    db.commit()

    return tokens

def logout_session(
    db: Session,
    session_id: UUID,
    user_id: int,
) -> None:

    session = auth_session_repository.lock_session(
        db, session_id
    )

    if session is None or session.user_id != user_id:
        raise InvalidRefreshTokenError(
            "Invalid authentication session"
        )

    if session.revoked_at is None:
        session.revoked_at = datetime.now(timezone.utc)

    db.commit()
def revoke_session_by_refresh_token(
    db: Session,
    raw_token: str,
) -> None:

    token_hash = hash_refresh_token(
        raw_token
    )

    session_id = (
        auth_session_repository
        .get_session_id_by_token_hash(
            db,
            token_hash,
        )
    )

    if session_id is None:
        return

    session = (
        auth_session_repository.lock_session(
            db,
            session_id,
        )
    )

    if session is None:
        return

    if session.revoked_at is None:

        session.revoked_at = datetime.now(
            timezone.utc
        )

    db.commit()