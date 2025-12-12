from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "MarketWatcher Pro API"
    APP_NAME: str = "MarketWatcher Pro"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "dev"
    DEBUG: bool = True

    DATABASE_URL: str

    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: str = "change-this-secret-key"

    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
    ]

    _ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()