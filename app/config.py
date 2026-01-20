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


class DevelopmentConfig(Config):
    """Development environment configuration."""

    DEBUG = True
    DB_PATH = (basedir / "flaskblog.db").resolve()
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DB_PATH}"


class ProductionConfig(Config):
    """Production environment configuration."""


class UnitTestConfig(Config):
    """Unit Test environment configuration."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False

    # Mock OAuth credentials for testing
    GOOGLE_CLIENT_ID = "test-client-id"
    GOOGLE_CLIENT_SECRET = "test-client-secret"

class SeleniumTestConfig(Config):
    """Selenium Test environment configuration."""

    TESTING = True
    OAUTH_BYPASS = True
    DB_PATH = (basedir / "tests/db/flaskblog-test.db").resolve()
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DB_PATH}"
    WTF_CSRF_ENABLED = False

    # Mock OAuth credentials for testing
    GOOGLE_CLIENT_ID = "test-client-id"
    GOOGLE_CLIENT_SECRET = "test-client-secret"


class SeleniumCSRFTestConfig(SeleniumTestConfig):
    """Selenium Test configuration with CSRF enabled for CSRF-specific tests."""

    WTF_CSRF_ENABLED = True
