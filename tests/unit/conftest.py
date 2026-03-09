"""Shared test fixtures and configuration.

Provides fixtures for application, database, clients, and sample data.
"""

import pytest
from flask import session as flask_session
from flask_login import login_user

from app import create_app
from app.config import UnitTestConfig
from app.extensions import db as _db
from tests.utils.test_data import (
    TEST_USER_1_DATA,
    TEST_USER_2_DATA,
    POST_DATA,
    DRAFT_POST_DATA,
    TAGS_DATA,
)
from tests.utils.factory import (
    add_user,
    add_post,
    add_tags,
)


@pytest.fixture
def app():
    """Create and configure unit test application instance.

    Returns:
        Flask: Configured test application
    """
    test_app = create_app(UnitTestConfig)

    with test_app.app_context():
        _db.create_all()
        yield test_app
        _db.session.remove()
        _db.drop_all()
        _db.engine.dispose()


@pytest.fixture
def db(app):  # pylint: disable=redefined-outer-name
    """Create clean database for each test.

    Args:
        app: Test application fixture

    Returns:
        SQLAlchemy: Database instance
    """
    with app.app_context():
        yield _db


@pytest.fixture
def client(app):  # pylint: disable=redefined-outer-name
    """Provide Flask test client.

    Args:
        app: Test application fixture

    Returns:
        FlaskClient: Test client instance
    """
    return app.test_client()


@pytest.fixture
def auth_client(client, sample_user):  # pylint: disable=redefined-outer-name,unused-argument
    """Provide authenticated test client.

    Args:
        client: Test client fixture
        db: Database fixture
        sample_user: Sample user fixture

    Returns:
        FlaskClient: Authenticated test client
    """
    with client.application.test_request_context():
        login_user(sample_user)
        flask_session["_user_id"] = str(sample_user.id)

    return client


@pytest.fixture
def sample_user(db):  # pylint: disable=redefined-outer-name
    """Create sample user for testing.

    Args:
        db: Database fixture

    Returns:
        User: Sample user instance
    """
    return add_user(db, TEST_USER_1_DATA)


@pytest.fixture
def sample_user_2(db):  # pylint: disable=redefined-outer-name
    """Create second sample user for testing.

    Args:
        db: Database fixture

    Returns:
        User: Second sample user instance
    """
    return add_user(db, TEST_USER_2_DATA)


@pytest.fixture
def sample_post(db, sample_user):  # pylint: disable=redefined-outer-name
    """Create sample post for testing.

    Args:
        db: Database fixture
        sample_user: Sample user fixture

    Returns:
        Post: Sample post instance
    """
    data = POST_DATA.copy()
    data["user_id"] = sample_user.id
    return add_post(db, data)


@pytest.fixture
def sample_draft_post(db, sample_user):  # pylint: disable=redefined-outer-name
    """Create sample draft post for testing.

    Args:
        db: Database fixture
        sample_user: Sample user fixture

    Returns:
        Post: Sample draft post instance
    """
    data = DRAFT_POST_DATA.copy()
    data["user_id"] = sample_user.id
    return add_post(db, data)


@pytest.fixture
def sample_tags(db):  # pylint: disable=redefined-outer-name
    """Create sample tags for testing.

    Args:
        db: Database fixture

    Returns:
        list: List of Tag instances
    """
    return add_tags(db, TAGS_DATA)
