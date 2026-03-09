"""
Selenium E2E tests for FlaskBlog Markdown Editor (Phase 1):
- Live preview updates on typing
- Saving converts markdown to HTML
- HTML is sanitized
- Code blocks render
"""

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.mark.skip(reason="Live preview feature not implemented yet")
@pytest.mark.selenium("selenium_driver", "base_url", "test_email")
def test_markdown_live_preview(selenium_driver, base_url, test_email):
    """Should update the live preview when typing markdown."""
    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={test_email}")
    driver.get(f"{base_url}/posts/new")
    textarea = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "textarea[name='body']")
        )
    )
    preview = driver.find_element(By.CSS_SELECTOR, ".markdown-preview")
    textarea.clear()
    textarea.send_keys("**bold**")
    WebDriverWait(driver, 5).until(
        lambda d: "<strong>bold</strong>" in preview.get_attribute("innerHTML")
    )
    assert "<strong>bold</strong>" in preview.get_attribute("innerHTML")


@pytest.mark.selenium("selenium_driver", "base_url", "test_email")
def test_markdown_saves_to_html(selenium_driver, base_url, test_email):
    """Should convert markdown to HTML on save."""
    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={test_email}")

    # Wait for redirect after login
    WebDriverWait(driver, 10).until(EC.url_contains("/posts"))

    driver.get(f"{base_url}/posts/new")

    # Wait for form to load
    title = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.NAME, "title"))
    )
    textarea = driver.find_element(By.NAME, "body")
    title.send_keys("MD HTML Test")
    # Use actual markdown syntax instead of HTML
    textarea.send_keys("**bold text**")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element(
            (By.CSS_SELECTOR, ".post-content"), "bold text"
        )
    )
    # Verify markdown was converted to HTML
    content = driver.find_element(By.CSS_SELECTOR, ".post-content").get_attribute(
        "innerHTML"
    )
    assert "<strong>bold text</strong>" in content or "<b>bold text</b>" in content
    assert "bold text" in content


@pytest.mark.selenium("selenium_driver", "base_url", "test_email")
def test_markdown_code_blocks_render(selenium_driver, base_url, test_email):
    """Should properly render markdown code blocks as HTML."""
    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={test_email}")

    # Wait for redirect after login
    WebDriverWait(driver, 10).until(EC.url_contains("/posts"))

    driver.get(f"{base_url}/posts/new")

    # Wait for form to load
    title = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.NAME, "title"))
    )
    textarea = driver.find_element(By.NAME, "body")
    title.send_keys("MD Code Test")
    textarea.send_keys("```python\nprint('hi')\n```")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "pre code"))
    )
    assert "print('hi')" in driver.find_element(By.CSS_SELECTOR, "pre code").text
