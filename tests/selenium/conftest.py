"""Shared test fixtures and configuration.

Provides fixtures for application, database, clients, and sample data.
"""

import pytest

from app import create_app
from app.config import SeleniumTestConfig
from app.extensions import db as _db
from tests.utils.test_data import TEST_USER_1_DATA
from tests.utils.factory import add_user

@pytest.fixture(scope="session")
def app():
    """Create and configure selenium test application instance.

    Session-scoped to work with pytest-flask's live_server fixture.

    Returns:
        Flask: Configured selenium test application
    """
    test_app = create_app(SeleniumTestConfig)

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
def sample_user(db, app):  # pylint: disable=redefined-outer-name
    """Create or get sample user for testing.

    Args:
        db: Database fixture
        app: Application fixture

    Returns:
        User: Sample user instance (detached - use email property only)
    """
    from app.models import User  # pylint: disable=import-outside-toplevel

    with app.app_context():
        # Check if user already exists
        existing_user = User.query.filter_by(email=TEST_USER_1_DATA['email']).first()
        if existing_user:
            # Store email before session closes
            user_email = existing_user.email
            user_id = existing_user.id
            # Return a simple namespace object with the email
            class UserProxy:
                """Proxy object that holds user data without session binding."""
                def __init__(self, email, user_id):
                    self.email = email
                    self.id = user_id
            return UserProxy(user_email, user_id)

        # Create new user if doesn't exist
        new_user = add_user(db, TEST_USER_1_DATA)
        user_email = new_user.email
        user_id = new_user.id
        # Return proxy object
        class UserProxy:
            """Proxy object that holds user data without session binding."""
            def __init__(self, email, user_id):
                self.email = email
                self.id = user_id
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

    server = make_server('127.0.0.1', 5000, app)
    thread = threading.Thread(target=server.serve_forever)
    thread.daemon = True
    thread.start()

    live_server_obj = LiveServer('127.0.0.1', 5000)
    yield live_server_obj

    server.shutdown()