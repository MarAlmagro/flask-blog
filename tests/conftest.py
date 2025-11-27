"""Shared test fixtures and configuration.

Provides fixtures for application, database, clients, and sample data.
"""

import pytest
from flask import session as flask_session
from flask_login import login_user

from app import create_app
from app.config import TestConfig
from app.extensions import db as _db
from app.models import Post, Tag, User


@pytest.fixture
def app():
    """Create and configure test application instance.

    Returns:
        Flask: Configured test application
    """
    test_app = create_app(TestConfig)

    with test_app.app_context():
        _db.create_all()
        yield test_app
        _db.session.remove()
        _db.drop_all()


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
    user = User(
        google_sub="test_google_sub_123",
        email="test@example.com",
        name="Test User",
        avatar_url="https://example.com/avatar.jpg",
    )
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def sample_user_2(db):  # pylint: disable=redefined-outer-name
    """Create second sample user for testing.

    Args:
        db: Database fixture

    Returns:
        User: Second sample user instance
    """
    user = User(
        google_sub="test_google_sub_456",
        email="test2@example.com",
        name="Test User 2",
        avatar_url="https://example.com/avatar2.jpg",
    )
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def sample_post(db, sample_user):  # pylint: disable=redefined-outer-name
    """Create sample post for testing.

    Args:
        db: Database fixture
        sample_user: Sample user fixture

    Returns:
        Post: Sample post instance
    """
    post = Post(
        user_id=sample_user.id,
        title="Test Post",
        slug="test-post",
        body_markdown="# Test Content\n\nThis is a test post.",
        body_html="<h1>Test Content</h1>\n<p>This is a test post.</p>",
        is_draft=False,
    )
    db.session.add(post)
    db.session.commit()
    return post


@pytest.fixture
def sample_draft_post(db, sample_user):  # pylint: disable=redefined-outer-name
    """Create sample draft post for testing.

    Args:
        db: Database fixture
        sample_user: Sample user fixture

    Returns:
        Post: Sample draft post instance
    """
    post = Post(
        user_id=sample_user.id,
        title="Draft Post",
        slug="draft-post",
        body_markdown="# Draft Content",
        body_html="<h1>Draft Content</h1>",
        is_draft=True,
    )
    db.session.add(post)
    db.session.commit()
    return post


@pytest.fixture
def sample_tags(db):  # pylint: disable=redefined-outer-name
    """Create sample tags for testing.

    Args:
        db: Database fixture

    Returns:
        list: List of Tag instances
    """
    tags = [
        Tag(name="python", slug="python"),
        Tag(name="flask", slug="flask"),
        Tag(name="testing", slug="testing"),
    ]
    for tag in tags:
        db.session.add(tag)
    db.session.commit()
    return tags
