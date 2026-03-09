"""Shared test fixtures and configuration.

Provides fixtures for application, database, clients, and sample data.
"""

import pytest
import os

from app import create_app
from app.config import SeleniumTestConfig, SeleniumCSRFTestConfig
from app.extensions import db as _db
from tests.utils.test_data import TEST_USER_1_DATA
from tests.utils.factory import add_user


@pytest.fixture(scope="session")
def app():
    """Create and configure selenium test application instance.

    Session-scoped to work with pytest-flask's live_server fixture.
    Creates database schema at session start and drops at session end.

    Returns:
        Flask: Configured selenium test application
    """
    # Use SeleniumCSRFTestConfig if CSRF_TEST environment variable is set
    config_class = (
        SeleniumCSRFTestConfig if os.environ.get("CSRF_TEST") else SeleniumTestConfig
    )
    test_app = create_app(config_class)

    with test_app.app_context():
        # Drop all tables if they exist and recreate (clean slate)
        _db.drop_all()
        _db.create_all()
        yield test_app
        # Clean up at session end
        _db.session.remove()
        _db.drop_all()
        _db.engine.dispose()


@pytest.fixture(autouse=True)
def db(app):  # pylint: disable=redefined-outer-name
    """Provide clean database for each test by truncating tables.

    This fixture runs automatically before each test (autouse=True).
    It truncates all tables to ensure test isolation while keeping
    the schema intact.

    Args:
        app: Test application fixture

    Returns:
        SQLAlchemy: Database instance
    """
    with app.app_context():
        # Truncate all tables before each test
        from app.models import User, Post, Tag  # pylint: disable=import-outside-toplevel

        # Get the association table
        from app.models import post_tags  # pylint: disable=import-outside-toplevel

        # Disable foreign key constraints temporarily (for SQLite)
        _db.session.execute(_db.text("PRAGMA foreign_keys = OFF"))

        # Truncate tables in reverse dependency order
        _db.session.execute(post_tags.delete())
        Post.query.delete()
        Tag.query.delete()
        User.query.delete()

        _db.session.commit()

        # Re-enable foreign key constraints
        _db.session.execute(_db.text("PRAGMA foreign_keys = ON"))
        _db.session.commit()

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
def sample_user(db, app):  # pylint: disable=redefined-outer-name
    """Create sample user for testing.

    Database is truncated before each test, so we always create a fresh user.

    Args:
        db: Database fixture (auto-truncates before test)
        app: Application fixture

    Returns:
        UserProxy: Proxy object with user email and id (session-independent)
    """

    class UserProxy:
        """Proxy object that holds user data without session binding."""

        def __init__(self, email, user_id):
            self.email = email
            self.id = user_id

    with app.app_context():
        # Database is clean, create new user
        new_user = add_user(db, TEST_USER_1_DATA)
        user_email = new_user.email
        user_id = new_user.id
        # Ensure the commit is fully written to disk for SQLite
        db.session.commit()
        db.session.flush()
        # Return proxy object (detached from session)
        return UserProxy(user_email, user_id)


@pytest.fixture()
def test_email(sample_user):
    """
    Returns:
        str: Email address of the sample user.
    """
    return sample_user.email


@pytest.fixture(scope="session")
def live_server(app):  # pylint: disable=redefined-outer-name
    """Start live test server for Selenium tests using threading.

    This custom implementation avoids multiprocessing issues on Windows.

    Args:
        app: Test application fixture

    Yields:
        LiveServer: Object with url() method that returns the server URL
    """
    import threading
    from werkzeug.serving import make_server

    class LiveServer:
        """Live server wrapper with url() method."""

        def __init__(self, host, port):
            self.host = host
            self.port = port

        def url(self):
            """Return the base URL of the server."""
            return f"http://{self.host}:{self.port}"

    server = make_server("127.0.0.1", 5000, app)
    thread = threading.Thread(target=server.serve_forever)
    thread.daemon = True
    thread.start()

    live_server_obj = LiveServer("127.0.0.1", 5000)
    yield live_server_obj

    server.shutdown()
