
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

@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
