"""
Selenium E2E tests for FlaskBlog CSRF Protection (Phase 1):
- POST request without CSRF token is rejected.
- Valid CSRF token is accepted.
"""

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

TEST_EMAIL = "testuser@example.com"


@pytest.mark.usefixtures("selenium_driver", "base_url")
def test_post_without_csrf_rejected(selenium_driver, base_url):
    """Should reject POST requests that are missing a CSRF token."""
    driver = selenium_driver
    # Get new post page and then simulate a request WITHOUT the CSRF token by removing it.
    driver.get(f"{base_url}/auth/callback/google?test_user={TEST_EMAIL}")
    driver.get(f"{base_url}/posts/new")
    title = driver.find_element(By.NAME, "title")
    body = driver.find_element(By.NAME, "body_markdown")
    title.send_keys("NO CSRF")
    body.send_keys("No CSRF test")
    # Remove CSRF input
    driver.execute_script("document.querySelector('[name=csrf_token]').remove();")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    # Should remain on page or see error
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "form[action='/posts/new']"))
    )
    assert "CSRF" in driver.page_source or "token" in driver.page_source


@pytest.mark.usefixtures("selenium_driver", "base_url")
def test_post_with_valid_csrf_accepted(selenium_driver, base_url):
    """Should accept POST requests with a valid CSRF token."""
    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={TEST_EMAIL}")
    driver.get(f"{base_url}/posts/new")
    title = driver.find_element(By.NAME, "title")
    body = driver.find_element(By.NAME, "body_markdown")
    title.send_keys("CSRF OK")
    body.send_keys("CSRF works!")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".post-content"))
    )
    assert "CSRF works!" in driver.page_source
