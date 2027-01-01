
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from app.repositories import user_repository
from app.schemas.auth import (
    UserRegister,
    UserLogin,
    TokenResponse,
)
from app.models import User
from app.services.auth_session_service import start_session

class DuplicateUserError(Exception):
    pass


class AuthenticationError(Exception):
    pass


DUMMY_PASSWORD_HASH = hash_password(
    "dummy-password-for-verification"
)


def register_user(db: Session, data: UserRegister) -> User:

    if user_repository.get_user_by_email(db, data.email):
        raise DuplicateUserError("Account already exists")

    if user_repository.get_user_by_username(db, data.username):
        raise DuplicateUserError("Account already exists")

    hashed_password = hash_password(
        data.password.get_secret_value()
    )

    try:
        user = user_repository.create_user(
            db=db,
            username=data.username,
            email=data.email,
            password_hash=hashed_password,
        )

        db.commit()

        return user

    except IntegrityError as exc:
        db.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise DuplicateUserError(
                "Account already exists"
            ) from exc

        raise



def login_user(
    db: Session,
    data: UserLogin,
) -> TokenResponse:

    user = user_repository.get_user_by_email(
        db, data.email
    )

    stored_hash = (
        user.password_hash
        if user
        else DUMMY_PASSWORD_HASH
    )

    password_valid = verify_password(
        data.password.get_secret_value(),
        stored_hash,
    )

    if not user or not password_valid or not user.is_active:
        raise AuthenticationError(
            "Invalid email or password"
        )

    return start_session(db, user.id)
