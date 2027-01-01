
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status,
)
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.auth import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse,
)
from app.services.auth_service import (
    register_user,
    login_user,
    DuplicateUserError,
    AuthenticationError,
)
from app.api.deps import get_current_user
from app.models import User
from app.schemas.auth import RefreshTokenRequest
from app.models import AuthSession
from app.api.deps import get_current_session

from app.services.auth_session_service import (
    rotate_refresh_token,
    logout_session,
    InvalidRefreshTokenError,
)
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    data: UserRegister,
    db: Session = Depends(get_db),
):
    try:
        return register_user(db, data)

    except DuplicateUserError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(
    data: UserLogin,
    response: Response,
    db: Session = Depends(get_db),
):
    try:
        tokens = login_user(db, data)

        response.headers["Cache-Control"] = "no-store"
        response.headers["Pragma"] = "no-cache"

        return tokens

    except AuthenticationError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

@router.get(
    "/me",
    response_model=UserResponse,
)
def get_me(
    current_user: User = Depends(get_current_user),
):
    return current_user

@router.post(
    "/refresh",
    response_model=TokenResponse,
)
def refresh(
    data: RefreshTokenRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    try:
        tokens = rotate_refresh_token(
            db,
            data.refresh_token.get_secret_value(),
        )

        response.headers["Cache-Control"] = "no-store"
        response.headers["Pragma"] = "no-cache"

        return tokens

    except InvalidRefreshTokenError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


@router.post(
    "/logout",
    status_code=204,
    response_class=Response,
)
def logout(
    session: AuthSession = Depends(get_current_session),
    db: Session = Depends(get_db),
):
    try:
        logout_session(
            db,
            session_id=session.id,
            user_id=session.user_id,
        )

        return Response(status_code=204)

    except InvalidRefreshTokenError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc),
        ) from exc
