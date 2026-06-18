"""Application configuration — environment-driven, validated once at startup.

A single ``Settings`` object is the source of truth for every environment (laptop,
Docker, CI, production). Secrets are never hard-coded; they arrive via environment
variables (see ``.env.example``). ``get_settings`` is cached so the object is built once.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    # --- App ---------------------------------------------------------------
    app_name: str = "AeroOps Platform"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"

    # --- Persistence -------------------------------------------------------
    # SQLite by default so the app + tests run with zero infrastructure;
    # Docker Compose overrides this with a PostgreSQL DSN.
    database_url: str = "sqlite:///./aeroops.db"
    auto_create_tables: bool = True
    seed_on_startup: bool = True

    # --- Cache (optional) --------------------------------------------------
    redis_url: str | None = None  # e.g. redis://redis:6379/0

    # --- Security ----------------------------------------------------------
    jwt_secret: str = "dev-secret-change-me"  # MUST be overridden in production
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # --- CORS --------------------------------------------------------------
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    # --- Observability -----------------------------------------------------
    log_json: bool = True
    log_level: str = "INFO"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    return Settings()
