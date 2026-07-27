"""
Conclave Backend — Configuration Management

All settings are loaded from environment variables with sensible defaults.
Never hardcode secrets. Always use .env for local development.
"""

from functools import lru_cache
from typing import List

from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ── Application ──────────────────────────────────────────────────────────
    APP_NAME: str = "Conclave"
    APP_VERSION: str = "1.1.0"
    APP_POSITIONING: str = "The Control Plane for AI"
    APP_ENV: str = Field(default="development", description="development | staging | production")
    DEBUG: bool = Field(default=False)
    SECRET_KEY: str = Field(default="change-me-in-production-please", min_length=32)

    # ── API ───────────────────────────────────────────────────────────────────
    API_V1_PREFIX: str = "/api/v1"
    DOCS_URL: str | None = "/docs"
    REDOC_URL: str | None = "/redoc"

    # ── CORS ──────────────────────────────────────────────────────────────────
    # Stored as a raw string to avoid pydantic-settings JSON parsing of list fields.
    # Use the `cors_origins` property to get the parsed list.
    CORS_ORIGINS_RAW: str = Field(
        default="http://localhost:3000,http://127.0.0.1:3000",
        alias="CORS_ORIGINS",
        description="Comma-separated list of allowed CORS origins",
    )

    @property
    def CORS_ORIGINS(self) -> List[str]:  # noqa: N802
        return [origin.strip() for origin in self.CORS_ORIGINS_RAW.split(",") if origin.strip()]

    # ── Database ─────────────────────────────────────────────────────────────
    DATABASE_URL: str = Field(
        default="sqlite+aiosqlite:///./conclave.db",
        description="Async database connection URL",
    )
    DATABASE_ECHO: bool = Field(default=False, description="Log all SQL statements")
    DATABASE_POOL_SIZE: int = Field(default=5)
    DATABASE_MAX_OVERFLOW: int = Field(default=10)

    # ── Redis ─────────────────────────────────────────────────────────────────
    REDIS_URL: str = Field(default="redis://localhost:6379/0")
    REDIS_ENABLED: bool = Field(default=False, description="Disable if Redis not available")

    # ── Ollama ────────────────────────────────────────────────────────────────
    OLLAMA_BASE_URL: str = Field(default="http://localhost:11434")
    OLLAMA_TIMEOUT: int = Field(default=120, description="Request timeout in seconds")

    # ── Logging ───────────────────────────────────────────────────────────────
    LOG_LEVEL: str = Field(default="INFO")
    LOG_FORMAT: str = Field(default="json", description="json | text")

    # ── AI Providers ──────────────────────────────────────────────────────────
    OPENAI_API_KEY: str | None = None
    ANTHROPIC_API_KEY: str | None = None
    GOOGLE_API_KEY: str | None = None
    OPENROUTER_API_KEY: str | None = None

    # ── Security ──────────────────────────────────────────────────────────────
    JWT_SECRET_KEY: str = Field(default="change-me-jwt-secret-in-production")
    JWT_ALGORITHM: str = Field(default="HS256")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=60 * 24)  # 24 hours
    RATE_LIMIT_REQUESTS: int = Field(default=100)
    RATE_LIMIT_WINDOW_SECONDS: int = Field(default=60)

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
        "extra": "ignore",
    }

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    @property
    def is_development(self) -> bool:
        return self.APP_ENV == "development"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached singleton of application settings."""
    return Settings()


# Module-level convenience alias
settings = get_settings()
