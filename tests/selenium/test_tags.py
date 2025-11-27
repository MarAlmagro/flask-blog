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

TEST_EMAIL = "testuser@example.com"


@pytest.mark.usefixtures("selenium_driver", "base_url")
def test_tags_parsing_and_trimming(selenium_driver, base_url):
    """Should parse, trim, and de-duplicate tags from user input."""
    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={TEST_EMAIL}")
    driver.get(f"{base_url}/posts/new")
    driver.find_element(By.NAME, "title").send_keys("Tag Parse Test")
    driver.find_element(By.NAME, "body_markdown").send_keys("tag content")
    tags_field = driver.find_element(By.NAME, "tags")
    tags_field.send_keys("  test1 , test2,test2 ,   test3 ")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".post-tags"))
    )
    tags_display = driver.find_element(By.CSS_SELECTOR, ".post-tags").text
    tags_list = [t.strip() for t in tags_display.split(",")]
    assert "test1" in tags_list
    assert "test2" in tags_list
    assert "test3" in tags_list
    # All trimmed, deduped
    assert len(tags_list) == len(set(tags_list))
