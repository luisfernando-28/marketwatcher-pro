from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ====== CONFIGURAÇÕES GERAIS ======
    PROJECT_NAME: str = "MarketWatcher Pro API"
    APP_NAME: str = "MarketWatcher Pro"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "dev"
    DEBUG: bool = True

    # ====== DATABASE ======
    DATABASE_URL: str  # obrigatório -> vem do .env

    # ====== API ======
    API_V1_PREFIX: str = "/api/v1"

    # ====== SEGURANÇA ======
    SECRET_KEY: str = "change-this-secret-key"  # opcional ou pode colocar no .env

    # ====== CORS (origens permitidas) ======
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
    ]

    # ====== CONFIG DO Pydantic Settings ======
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # ignora variáveis extras no .env, evita erros
    )


def get_settings() -> Settings:
    return Settings()