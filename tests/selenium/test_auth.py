"""
Selenium E2E tests for FlaskBlog Authentication (Phase 1):
- Login using test_user bypass
- Login redirects to dashboard
- Logout clears session
- Accessing protected routes without login redirects to /auth/login
- Accessing /posts/new and /posts/<id>/edit without auth redirects to login
"""

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

TEST_EMAIL = "testuser@example.com"


@pytest.mark.usefixtures("selenium_driver", "base_url")
def test_login_bypass(selenium_driver, base_url):
    """Should login via test_user bypass and reach the posts page."""
    driver = selenium_driver

    # Trigger bypass login
    driver.get(f"{base_url}/auth/callback/google?test_user={TEST_EMAIL}")

    # Wait until the posts page is visible
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "h1"))
    )

    # Validate we are in /posts/
    assert "/posts" in driver.current_url

    # Validate the page content indicates successful login
    assert "My Posts" in driver.page_source


@pytest.mark.usefixtures("selenium_driver", "base_url")
def test_logout_clears_session(selenium_driver, base_url):
    """Should log out and clear session so protected pages become inaccessible."""
    driver = selenium_driver

    # 1. Login via bypass
    driver.get(f"{base_url}/auth/callback/google?test_user={TEST_EMAIL}")
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "h1"))
    )
    assert "/posts" in driver.current_url

    # 2. Logout
    driver.get(f"{base_url}/auth/logout")

    # 3. Try to access a protected page
    driver.get(f"{base_url}/posts/")

    # 4. Wait for redirect to an external OAuth domain
    WebDriverWait(driver, 10).until(EC.url_contains("accounts.google.com"))

    # 5. Confirm user is NOT in the app anymore
    assert "accounts.google.com" in driver.current_url


@pytest.mark.usefixtures("selenium_driver", "base_url")
def test_protected_route_requires_login(selenium_driver, base_url):
    """Unauthenticated users should be redirected to external OAuth login."""
    driver = selenium_driver
    protected_urls = [f"{base_url}/posts/new", f"{base_url}/posts/1/edit"]
    for url in protected_urls:
        driver.get(url)
        # Wait for redirect to an external OAuth domain
        WebDriverWait(driver, 10).until(EC.url_contains("accounts.google.com"))

        assert "accounts.google.com" in driver.current_url
