# pylint: disable=too-few-public-methods

"""Application configuration module.

Defines configuration classes for different environments.
All sensitive values must come from environment variables.
"""

import os
from pathlib import Path

basedir = Path(__file__).parent.parent


class Config:
    """Base configuration class.

    Contains common configuration settings used across all environments.
    """

    OAUTH_BYPASS = False
    TESTING = False
    DEBUG = False

    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-key-change-in-production"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # OAuth configuration
    GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET")

    # LLM API configuration
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

    # CORS configuration for future SPA support
    CORS_ORIGINS = os.environ.get(
        "CORS_ORIGINS", "http://localhost:3000,http://localhost:5173"
    ).split(",")
    CORS_SUPPORTS_CREDENTIALS = True
    CORS_ALLOW_HEADERS = ["Content-Type", "Authorization", "X-CSRF-TOKEN"]
    CORS_METHODS = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]

    # Logging configuration
    LOG_DIR = Path(os.environ.get("LOG_DIR", basedir / "logs"))
    LOG_FILE = os.environ.get("LOG_FILE", "flask-blog.log")
    LOG_MAX_BYTES = int(os.environ.get("LOG_MAX_BYTES", 10240000))
    LOG_BACKUP_COUNT = int(os.environ.get("LOG_BACKUP_COUNT", 10))

    # Swagger/API Documentation configuration
    SWAGGER = {
        "title": "Flask Blog API",
        "uiversion": 3,
        "version": "1.0.0",
        "description": "API documentation for Flask Blog application",
        "termsOfService": "",
        "hide_top_bar": False,
        "specs": [
            {
                "endpoint": "apispec",
                "route": "/apispec.json",
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/api/docs/",
    }


class DevelopmentConfig(Config):
    """Development environment configuration."""

    DEBUG = True
    DB_PATH = Path(os.environ.get("DEV_DB_PATH", basedir / "flaskblog.db")).resolve()
    SQLALCHEMY_DATABASE_URI = os.environ.get("DEV_DATABASE_URL", f"sqlite:///{DB_PATH}")


class ProductionConfig(Config):
    """Production environment configuration.

    Uses PostgreSQL/MySQL for production database.
    Requires DATABASE_URL environment variable.
    """

    # Database configuration
    # Format: postgresql://user:password@host:port/database
    # or mysql://user:password@host:port/database
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")

    # Connection pool settings for production
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,  # Verify connections before using
        "pool_recycle": 300,  # Recycle connections every 5 minutes
        "pool_size": 10,  # Connection pool size
        "max_overflow": 20,  # Allow up to 20 overflow connections
    }

    # Security - SECRET_KEY must be set via environment variable
    SECRET_KEY = os.environ.get("SECRET_KEY")

    # Session configuration
    SESSION_COOKIE_SECURE = True  # HTTPS only
    SESSION_COOKIE_HTTPONLY = True  # JavaScript cannot access
    SESSION_COOKIE_SAMESITE = "Lax"  # CSRF protection

    # CSRF protection
    WTF_CSRF_TIME_LIMIT = None  # No time limit on CSRF tokens
    WTF_CSRF_SSL_STRICT = True  # Require HTTPS for CSRF

    # Additional security headers
    PREFERRED_URL_SCHEME = "https"

    def __init__(self):
        """Validate required production settings."""
        super().__init__()
        if not self.SECRET_KEY:
            raise ValueError(
                "SECRET_KEY environment variable must be set in production"
            )


class UnitTestConfig(Config):
    """Unit Test environment configuration."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False

    # SQLite engine options to prevent connection warnings
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": False,
        "poolclass": None,
    }

    # Mock OAuth credentials for testing
    GOOGLE_CLIENT_ID = "test-client-id"
    GOOGLE_CLIENT_SECRET = "test-client-secret"


class SeleniumTestConfig(Config):
    """Selenium Test environment configuration."""

    TESTING = True
    OAUTH_BYPASS = True
    DB_PATH = Path(
        os.environ.get("TEST_DB_PATH", basedir / "tests/db/flaskblog-test.db")
    ).resolve()
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "TEST_DATABASE_URL", f"sqlite:///{DB_PATH}"
    )
    WTF_CSRF_ENABLED = False

    # SQLite engine options to prevent connection warnings
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": False,
        "poolclass": None,
    }

    # Mock OAuth credentials for testing
    GOOGLE_CLIENT_ID = "test-client-id"
    GOOGLE_CLIENT_SECRET = "test-client-secret"


class SeleniumCSRFTestConfig(SeleniumTestConfig):
    """Selenium Test configuration with CSRF enabled for CSRF-specific tests."""

    WTF_CSRF_ENABLED = True
