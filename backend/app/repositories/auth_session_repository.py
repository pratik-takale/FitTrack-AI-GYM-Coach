
from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AuthSession, RefreshToken


def create_session(
    db: Session,
    user_id: int,
    expires_at: datetime,
) -> AuthSession:

    session = AuthSession(
        user_id=user_id,
        expires_at=expires_at,
    )

    db.add(session)
    db.flush()

    return session


def create_refresh_token(
    db: Session,
    session_id: UUID,
    token_hash: str,
) -> RefreshToken:

    token = RefreshToken(
        session_id=session_id,
        token_hash=token_hash,
    )

    db.add(token)
    db.flush()

    return token


def get_session_by_id(
    db: Session,
    session_id: UUID,
) -> AuthSession | None:

    return db.get(AuthSession, session_id)


def lock_session(
    db: Session,
    session_id: UUID,
) -> AuthSession | None:

    statement = (
        select(AuthSession)
        .where(AuthSession.id == session_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    return db.scalar(statement)

def get_session_id_by_token_hash(
    db: Session,
    token_hash: str,
) -> UUID | None:

    statement = select(
        RefreshToken.session_id
    ).where(
        RefreshToken.token_hash == token_hash
    )

    return db.scalar(statement)


def get_token_by_hash(
    db: Session,
    token_hash: str,
) -> RefreshToken | None:

    statement = select(RefreshToken).where(
        RefreshToken.token_hash == token_hash
    )

    return db.scalar(statement)
