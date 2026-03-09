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


@pytest.fixture(scope="function")
def base_url(live_server):
    """Base URL for FlaskBlog E2E tests.

    Uses pytest-flask's live_server fixture to start the Flask app automatically.

    Args:
        live_server: pytest-flask fixture that starts the Flask app

    Returns:
        str: Base URL of the running test server
    """
    return live_server.url()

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

