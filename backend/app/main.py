from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.api.browser_auth import (
    router as browser_auth_router,
)
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.api.dashboard import router as dashboard_router
from redis.exceptions import RedisError

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings

from app.core.logging import setup_logging, get_logger

from app.core.exceptions import (
    global_exception_handler,
    validation_exception_handler,
)

from app.db.redis import get_redis
from app.db.session import engine

from app.api.exercises import router as exercise_router
from app.api.auth import router as auth_router
from app.api.workouts import router as workout_router

from app.websockets.workout import router as workout_ws_router

from app.services.coach_runtime import coach_runtime


# --------------------------------------------------
# Logging Configuration
# --------------------------------------------------

setup_logging()

logger = get_logger(__name__)


# --------------------------------------------------
# Application Lifespan
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info(
        "Starting %s",
        settings.APP_NAME,
    )

    logger.info(
        "Environment: %s",
        settings.APP_ENV,
    )

    try:

        async with coach_runtime(app):

            yield

    finally:

        logger.info(
            "Application shutting down"
        )


# --------------------------------------------------
# FastAPI Application
# --------------------------------------------------

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    description="AI-powered real-time fitness coaching API",
    lifespan=lifespan,
)

# --------------------------------------------------
# CORS Middleware
# --------------------------------------------------
app.add_middleware(
    CORSMiddleware,

    allow_origins=settings.CORS_ALLOWED_ORIGINS,

    allow_credentials=True,

    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ],

    allow_headers=[
        "Authorization",
        "Content-Type",
        "Accept",
        "X-FitTrack-Request",
    ],

    max_age=600,
)
# --------------------------------------------------
# Exception Handlers
# --------------------------------------------------

app.add_exception_handler(
    Exception,
    global_exception_handler,
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,
)


# --------------------------------------------------
# API Routers
# --------------------------------------------------

app.include_router(
    exercise_router,
    prefix=settings.API_V1_PREFIX,
)

app.include_router(
    auth_router,
    prefix=settings.API_V1_PREFIX,
)

app.include_router(
    workout_ws_router,
    prefix=settings.API_V1_PREFIX,
)

app.include_router(
    workout_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    browser_auth_router,

    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    dashboard_router,
    prefix=settings.API_V1_PREFIX,
)
# --------------------------------------------------
# Root Endpoint
# --------------------------------------------------

@app.get("/")
def root():

    return {
        "message": f"Welcome to {settings.APP_NAME}"
    }


# --------------------------------------------------
# Health Check
# --------------------------------------------------

@app.get("/health", tags=["Health"])
def health_check():

    return {
        "status": "healthy",
        "service": "fittrack-backend",
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
    }


# --------------------------------------------------
# Database Health Check
# --------------------------------------------------

@app.get("/health/db", tags=["Health"])
def database_health():

    try:

        with engine.connect() as connection:

            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected",
        }

    except SQLAlchemyError:

        logger.exception(
            "Database health check failed"
        )

        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "database": "disconnected",
            },
        )


# --------------------------------------------------
# Redis Health Check
# --------------------------------------------------

@app.get("/health/redis", tags=["Health"])
def redis_health():

    try:

        redis_client = get_redis()

        if not redis_client.ping():

            raise RedisError("Redis ping failed")

        return {
            "status": "healthy",
            "redis": "connected",
        }

    except RedisError:

        logger.exception(
            "Redis health check failed"
        )

        raise HTTPException(
            status_code=503,
            detail="Redis service unavailable",
        )