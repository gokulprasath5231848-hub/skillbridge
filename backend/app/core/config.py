from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "CIT SkillBridge"
    app_env: Literal["development", "staging", "production", "test"] = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"

    session_secret_key: str = ""
    csrf_secret_key: str = ""
    cors_allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    database_url: str = "postgresql+psycopg://skillbridge_app:skillbridge_dev_password@localhost:5432/cit_skillbridge"
    migration_database_url: str | None = None

    codeforces_api_base_url: str = "https://codeforces.com/api"
    codeforces_timeout_seconds: int = 10
    codeforces_max_response_bytes: int = 5_242_880

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_allowed_origins.split(",") if origin.strip()]

    def validate_production_secrets(self) -> None:
        if self.app_env == "production":
            if len(self.session_secret_key) < 32 or len(self.csrf_secret_key) < 32:
                raise RuntimeError(
                    "SESSION_SECRET_KEY and CSRF_SECRET_KEY must be >=32 chars in production."
                )


@lru_cache
def get_settings() -> Settings:
    return Settings()
