
from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.logging import get_logger
from fastapi.exceptions import RequestValidationError

logger = get_logger(__name__)


async def global_exception_handler(request: Request, exc: Exception):
    logger.error(
        "Unhandled error: %s %s",
        request.method,
        request.url.path,
        exc_info=exc,
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected server error occurred."
        },
    )

async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    errors = [
        {
            "loc": error["loc"],
            "type": error["type"],
            "msg": "Invalid field value",
        }
        for error in exc.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={"detail": errors},
    )
