
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.core.logging import setup_logging, get_logger
from app.core.exceptions import global_exception_handler
from app.websockets.workout import router as workout_ws_router
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from fastapi.responses import JSONResponse
from app.api.exercises import router as exercise_router
from app.db.session import engine
from app.api.auth import router as auth_router
from fastapi.exceptions import RequestValidationError
from app.core.exceptions import validation_exception_handler
setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting %s", settings.APP_NAME)
    logger.info("Environment: %s", settings.APP_ENV)

    yield

    logger.info("Application shutting down")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    description="AI-powered real-time fitness coaching API",
    lifespan=lifespan,
)
app.include_router(
    exercise_router,
    prefix=settings.API_V1_PREFIX
)
app.add_exception_handler(Exception, global_exception_handler)
app.include_router(
    auth_router,
    prefix=settings.API_V1_PREFIX
)
app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)
app.include_router(
    workout_ws_router,
    prefix=settings.API_V1_PREFIX
)
@app.get("/")
def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}"
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "fittrack-backend",
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
    }

@app.get("/health/db", tags=["Health"])
def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except SQLAlchemyError:
        logger.exception("Database health check failed")

        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "database": "disconnected"
            }
        )
