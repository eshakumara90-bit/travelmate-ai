"""Application configuration using Pydantic Settings."""
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables or .env file."""

    app_name: str = "TravelMate AI - Advanced Edition"
    environment: str = "development"
    debug: bool = True

    # Database: SQLite by default for zero-config local execution; PostgreSQL in Docker/Prod
    database_url: str = f"sqlite:///{(BASE_DIR / 'travelmate.db').as_posix()}"

    # Security & Encryption
    jwt_secret_key: str = "travelmate-dev-secret-key-change-in-production-2026"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440
    document_encryption_key: str = ""

    # Optional LLM APIs
    openai_api_key: str = ""
    gemini_api_key: str = ""

    # Optional External Travel APIs
    openweather_api_key: str = ""
    google_maps_api_key: str = ""

    # Operational limits
    rate_limit_per_minute: int = 120
    max_upload_size_mb: int = 10

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
