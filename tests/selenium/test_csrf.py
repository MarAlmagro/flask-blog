"""
Selenium E2E tests for FlaskBlog CSRF Protection (Phase 1):
- POST request without CSRF token is rejected.
- Valid CSRF token is accepted.
"""

import os
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.mark.skipif(
    not os.environ.get('CSRF_TEST'),
    reason="CSRF protection disabled in SeleniumTestConfig (WTF_CSRF_ENABLED=False)"
)
@pytest.mark.selenium("selenium_driver", "base_url", "test_email")
def test_post_without_csrf_rejected(selenium_driver, base_url, test_email):
    """Should reject POST requests that are missing a CSRF token."""
    driver = selenium_driver
    # Get new post page and then simulate a request WITHOUT the CSRF token by removing it.
    driver.get(f"{base_url}/auth/callback/google?test_user={test_email}")
    driver.get(f"{base_url}/posts/new")
    title = driver.find_element(By.NAME, "title")
    body = driver.find_element(By.NAME, "body")
    title.send_keys("NO CSRF")
    body.send_keys("No CSRF test")
    # Remove CSRF input
    driver.execute_script("document.querySelector('[name=csrf_token]').remove();")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    # Should see error page (400 Bad Request) or remain on form
    WebDriverWait(driver, 10).until(
        lambda d: "400" in d.page_source or "CSRF" in d.page_source or "token" in d.page_source or "error" in d.page_source.lower()
    )
    # Verify we're not on a successful post view page
    assert "/posts/" not in driver.current_url or driver.current_url.endswith("/posts/new")


@pytest.mark.selenium("selenium_driver", "base_url", "test_email")
def test_post_with_valid_csrf_accepted(selenium_driver, base_url, test_email):
    """Should accept POST requests with a valid CSRF token."""
    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={test_email}")

    # Wait for redirect after login
    WebDriverWait(driver, 10).until(EC.url_contains("/posts"))

    driver.get(f"{base_url}/posts/new")

    # Wait for form to load
    title = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.NAME, "title"))
    )
    body = driver.find_element(By.NAME, "body")
    title.send_keys("CSRF OK")
    body.send_keys("CSRF works!")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".post-content"))
    )
    assert "CSRF works!" in driver.page_source
