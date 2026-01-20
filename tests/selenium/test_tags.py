"""
Selenium E2E tests for FlaskBlog Tag Basics (Phase 1):
- Tags parsed (comma-separated)
- Tags trimmed
- No duplicate tags created
"""

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.mark.selenium("selenium_driver", "base_url", "test_email")
def test_tags_parsing_and_trimming(selenium_driver, base_url, test_email):
    """Should parse, trim, and de-duplicate tags from user input."""
    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={test_email}")

    # Wait for redirect after login
    WebDriverWait(driver, 10).until(EC.url_contains("/posts"))

    driver.get(f"{base_url}/posts/new")

    # Wait for form to be fully loaded
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.NAME, "title"))
    )

    driver.find_element(By.NAME, "title").send_keys("Tag Parse Test")
    driver.find_element(By.NAME, "body").send_keys("tag content")
    tags_field = driver.find_element(By.NAME, "tags")
    tags_field.send_keys("  test1 , test2,test2 ,   test3 ")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    # Wait for redirect to post view page (not /posts/new)
    WebDriverWait(driver, 15).until(
        lambda d: "/posts/" in d.current_url and not d.current_url.endswith("/posts/new")
    )

    # Wait for post content to be visible
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".post-content"))
    )

    # Tags are displayed as individual badges, not comma-separated
    tag_badges = driver.find_elements(By.CSS_SELECTOR, ".tag-badge")
    tags_list = [badge.text.strip() for badge in tag_badges]

    assert "test1" in tags_list
    assert "test2" in tags_list
    assert "test3" in tags_list
    # All trimmed, deduped - should have exactly 3 unique tags
    assert len(tags_list) == 3
    assert len(tags_list) == len(set(tags_list))
