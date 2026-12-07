"""Environment-based configuration classes for the Flask application."""

import os


def _normalize_database_url(url: str | None) -> str | None:
    """Normalize legacy postgres:// URLs for SQLAlchemy compatibility."""
    if url and url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql://", 1)
    return url


def _parse_cors_origins(raw_origins: str | None) -> list[str]:
    """Parse comma-separated CORS origins into a clean list."""
    if not raw_origins:
        return []
    return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]


class Config:
    """Base configuration shared across all environments."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    MAX_CONTENT_LENGTH = 1 * 1024 * 1024
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_DATABASE_URI = _normalize_database_url(os.getenv("DATABASE_URL"))
    CORS_ORIGINS = _parse_cors_origins(
        os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    )


class DevelopmentConfig(Config):
    """Local development configuration defaulting to SQLite."""

    DEBUG = True
    SQLALCHEMY_DATABASE_URI = (
        _normalize_database_url(os.getenv("DATABASE_URL"))
        or "sqlite:///job_tracker.db"
    )


class TestingConfig(Config):
    """Isolated testing configuration using an in-memory SQLite database."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(Config):
    """Production configuration requiring an explicit DATABASE_URL."""

    DEBUG = False


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
