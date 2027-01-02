
from functools import lru_cache
from pathlib import Path
from typing import Literal
from pydantic import SecretStr, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    APP_NAME: str = "FitTrack AI Gym Coach"
    APP_VERSION: str = "1.0.0"
    APP_ENV: Literal["development", "testing", "production"] = "development"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"
    # Database configuration
    DATABASE_URL: str
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
    # Authentication settings
    JWT_SECRET_KEY: SecretStr = Field(min_length=32)

    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
    default=15,
    gt=0
    )
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(
    default=7,
    gt=0,
    le=30
)

# WebSocket configuration

    WS_ALLOWED_ORIGINS: list[str] = Field(
    default_factory=lambda: [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]
)

    WS_AUTH_TIMEOUT_SECONDS: int = Field(
    default=5,
    gt=0,
)

    WS_MAX_MESSAGE_BYTES: int = Field(
    default=65536,
    gt=0,
)

    WS_SESSION_RECHECK_SECONDS: int = Field(
    default=10,
    gt=0,
)

    WS_IDLE_TIMEOUT_SECONDS: int = Field(
    default=30,
    gt=0,
)
    WS_MAX_CONNECTIONS: int = Field(default=100, gt=0)

    WS_MAX_CONNECTIONS_PER_USER: int = Field(
    default=2,
    gt=0,
)

    WS_MAX_PENDING_AUTH: int = Field(default=20, gt=0)

    WS_MESSAGES_PER_SECOND: float = Field(
    default=30.0,
    gt=0,
)

    WS_MESSAGE_BURST: int = Field(default=30, gt=0)
    # Redis Configuration
    REDIS_URL: str = "redis://127.0.0.1:6380/0"
    REDIS_MAX_CONNECTIONS: int = 20
    REDIS_SOCKET_TIMEOUT: float = 2.0
    REDIS_CONNECT_TIMEOUT: float = 2.0
    REDIS_WORKOUT_TTL_SECONDS: int = 3600
    WS_WORKOUT_RECHECK_SECONDS: float = 2.0
    # AI Coaching Configuration

    COACH_ENABLED: bool = False

    GROQ_API_KEY: SecretStr | None = None

    GROQ_MODEL: str = "openai/gpt-oss-120b"

    GROQ_TIMEOUT_SECONDS: float = 5.0

    GROQ_MAX_RETRIES: int = 0

    COACH_TEMPERATURE: float = 0.3

    COACH_MAX_COMPLETION_TOKENS: int = 512

    COACH_COOLDOWN_SECONDS: int = 8

    COACH_QUEUE_SIZE: int = 4
    COACH_EVENT_TTL_SECONDS: int = 86400
    COACH_WORKER_COUNT: int = 2
    # Frontend CORS configuration
    CORS_ALLOWED_ORIGINS: list[str] = Field(
    default_factory=list
)
    # Browser authentication
    AUTH_COOKIE_SECURE: bool = True
@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
