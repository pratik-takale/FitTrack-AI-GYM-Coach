import re

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    Response,
    status,
)

from fastapi.responses import JSONResponse

from sqlalchemy.orm import Session

from app.core.config import settings

from app.db.session import get_db

from app.schemas.auth import (
    UserLogin,
    TokenResponse,
    BrowserTokenResponse,
)

from app.services.auth_service import (
    login_user,
    AuthenticationError,
)

from app.services.auth_session_service import (
    rotate_refresh_token,
    revoke_session_by_refresh_token,
    InvalidRefreshTokenError,
)


router = APIRouter(
    prefix="/auth/browser",
    tags=["Browser Authentication"],
)


# --------------------------------------------------
# Cookie Configuration
# --------------------------------------------------

COOKIE_SECURE = (
    settings.AUTH_COOKIE_SECURE
    or settings.APP_ENV not in (
        "development",
        "testing",
    )
)

COOKIE_NAME = (
    "__Host-fittrack_refresh"
    if COOKIE_SECURE
    else "fittrack_refresh"
)

COOKIE_PATH = "/"

COOKIE_SAMESITE = "strict"


# --------------------------------------------------
# Browser Request Protection
# --------------------------------------------------

def require_browser_request(
    request: Request,
) -> None:

    origin = request.headers.get("origin")

    browser_header = request.headers.get(
        "X-FitTrack-Request"
    )

    if (
        not origin
        or origin == "null"
        or origin == "*"
        or origin not in settings.CORS_ALLOWED_ORIGINS
    ):

        raise HTTPException(
            status_code=403,
            detail="Untrusted browser origin",
        )

    if browser_header != "1":

        raise HTTPException(
            status_code=403,
            detail="Invalid browser request",
        )


# --------------------------------------------------
# Cookie Utilities
# --------------------------------------------------

def set_no_cache_headers(
    response: Response,
) -> None:

    response.headers["Cache-Control"] = "no-store"

    response.headers["Pragma"] = "no-cache"


def set_refresh_cookie(
    response: Response,
    refresh_token: str,
) -> None:

    response.set_cookie(
        key=COOKIE_NAME,

        value=refresh_token,

        httponly=True,

        secure=COOKIE_SECURE,

        samesite=COOKIE_SAMESITE,

        path=COOKIE_PATH,
    )


def clear_refresh_cookie(
    response: Response,
) -> None:

    response.delete_cookie(
        key=COOKIE_NAME,

        path=COOKIE_PATH,

        httponly=True,

        secure=COOKIE_SECURE,

        samesite=COOKIE_SAMESITE,
    )


def read_refresh_cookie(
    request: Request,
) -> str | None:

    token = request.cookies.get(
        COOKIE_NAME
    )

    if not token:
        return None

    if re.fullmatch(
        r"[A-Za-z0-9_-]{43}",
        token,
    ) is None:

        return None

    return token


def build_browser_response(
    response: Response,
    tokens: TokenResponse,
) -> BrowserTokenResponse:

    set_refresh_cookie(
        response,
        tokens.refresh_token,
    )

    set_no_cache_headers(
        response
    )

    return BrowserTokenResponse(
        access_token=tokens.access_token,

        token_type=tokens.token_type,

        expires_in=tokens.expires_in,
    )


def invalid_refresh_response() -> JSONResponse:

    response = JSONResponse(
        status_code=401,

        content={
            "detail":
                "Invalid or expired refresh session"
        },

        headers={
            "WWW-Authenticate": "Bearer",
        },
    )

    clear_refresh_cookie(
        response
    )

    set_no_cache_headers(
        response
    )

    return response


# --------------------------------------------------
# Browser Login
# --------------------------------------------------

@router.post(
    "/login",

    response_model=BrowserTokenResponse,

    dependencies=[
        Depends(require_browser_request),
    ],
)
def browser_login(
    data: UserLogin,

    response: Response,

    db: Session = Depends(get_db),
):

    try:

        tokens = login_user(
            db,
            data,
        )

        return build_browser_response(
            response,
            tokens,
        )

    except AuthenticationError as exc:

        raise HTTPException(
            status_code=401,

            detail=str(exc),

            headers={
                "WWW-Authenticate": "Bearer",

                "Cache-Control": "no-store",
            },
        ) from exc


# --------------------------------------------------
# Browser Refresh
# --------------------------------------------------

@router.post(
    "/refresh",

    response_model=BrowserTokenResponse,

    dependencies=[
        Depends(require_browser_request),
    ],
)
def browser_refresh(
    request: Request,

    response: Response,

    db: Session = Depends(get_db),
):

    refresh_token = read_refresh_cookie(
        request
    )

    if refresh_token is None:

        return invalid_refresh_response()

    try:

        tokens = rotate_refresh_token(
            db,
            refresh_token,
        )

        return build_browser_response(
            response,
            tokens,
        )

    except InvalidRefreshTokenError:

        return invalid_refresh_response()


# --------------------------------------------------
# Browser Logout
# --------------------------------------------------

@router.post(
    "/logout",

    status_code=status.HTTP_204_NO_CONTENT,

    response_class=Response,

    dependencies=[
        Depends(require_browser_request),
    ],
)
def browser_logout(
    request: Request,

    db: Session = Depends(get_db),
):

    refresh_token = read_refresh_cookie(
        request
    )

    if refresh_token is not None:

        revoke_session_by_refresh_token(
            db,
            refresh_token,
        )

    response = Response(
        status_code=204,
    )

    clear_refresh_cookie(
        response
    )

    set_no_cache_headers(
        response
    )

    return response