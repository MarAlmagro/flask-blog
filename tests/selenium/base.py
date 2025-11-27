"""
Pytest fixtures for Selenium E2E tests for FlaskBlog.

- Launches Chrome using webdriver-manager (no manual download needed).
- Assumes Flask app is running on http://127.0.0.1:5000 (OAuth bypass via ?test_user=<email>).
- Provides a selenium_driver fixture (headless, with implicit wait, teardown included).
- Provides base_url fixture.
- All tests should import these fixtures and use pytest (no unittest).
- Never use time.sleep(). Only use waits.
"""

import os
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from app import create_app
from app.extensions import db
from app.models import User


@pytest.fixture(scope="session")
def base_url():
    """Base URL for FlaskBlog E2E tests."""
    return "http://127.0.0.1:5000"


@pytest.fixture(scope="function")
def selenium_driver():
    """
    Provides a Selenium Chrome WebDriver. Headless, with implicit wait. Quits after test.
    """
    chrome_options = Options()

    # Headless mode unless SELENIUM_HEADLESS=0
    if os.getenv("SELENIUM_HEADLESS") != "0":
        chrome_options.add_argument("--headless=new")

    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")

    driver = webdriver.Chrome(
        service=ChromeService(ChromeDriverManager().install()), options=chrome_options
    )

    driver.implicitly_wait(5)
    driver.set_page_load_timeout(15)

    yield driver
    driver.quit()


@pytest.fixture(scope="session", autouse=True)
def ensure_test_user_exists():
    """
    Ensures that the Selenium E2E test user exists in the persistent database.

    Uses DevelopmentConfig (because Selenium must run against a real DB, not TestConfig).
    """
    app = create_app()  # DevelopmentConfig by default
    with app.app_context():
        email = "testuser@example.com"

        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(
                email=email, name="Test User", google_sub="test-sub", avatar_url=""
            )
            db.session.add(user)
            db.session.commit()
            print(f"[Selenium Setup] Created test user: {email}")
        else:
            print(f"[Selenium Setup] Test user already exists: {email}")
