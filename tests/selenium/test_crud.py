"""
Selenium E2E tests for FlaskBlog Posts CRUD (Phase 1):
- Create: Title and body required, draft toggle
- Edit: HTML regenerated on change, preserved if unchanged
- Delete: Post removed, only owner can delete
"""

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

TEST_EMAIL = "testuser@example.com"


@pytest.mark.usefixtures("selenium_driver", "base_url")
def test_create_post_requires_fields(selenium_driver, base_url):
    """Should enforce required fields for post creation (title, body)."""
    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={TEST_EMAIL}")
    driver.get(f"{base_url}/posts/new")
    # Submit with no data, expect validation error
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    assert "required" in driver.page_source or "Title is required" in driver.page_source
    # Submit with title only, expect body required error
    driver.find_element(By.NAME, "title").send_keys("T")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    assert "required" in driver.page_source or "Body" in driver.page_source


@pytest.mark.usefixtures("selenium_driver", "base_url")
def test_create_draft_post_and_publish(selenium_driver, base_url):
    """Should allow draft post creation and publishing via toggle."""
    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={TEST_EMAIL}")
    driver.get(f"{base_url}/posts/new")
    driver.find_element(By.NAME, "title").send_keys("Draft Post")
    driver.find_element(By.NAME, "body_markdown").send_keys("Draft content")
    draft_toggle = driver.find_element(By.NAME, "is_draft")
    if not draft_toggle.is_selected():
        draft_toggle.click()
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    assert "Draft Post" in driver.page_source
    assert "Draft" in driver.page_source
    # Publish it
    driver.find_element(By.LINK_TEXT, "Edit").click()
    draft_toggle = driver.find_element(By.NAME, "is_draft")
    if draft_toggle.is_selected():
        draft_toggle.click()
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    assert "Draft" not in driver.page_source


@pytest.mark.usefixtures("selenium_driver", "base_url")
def test_edit_post_regenerates_html(selenium_driver, base_url):
    """Should regenerate HTML when markdown is edited."""
    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={TEST_EMAIL}")
    driver.get(f"{base_url}/posts/new")
    driver.find_element(By.NAME, "title").send_keys("Edit HTML Test")
    driver.find_element(By.NAME, "body_markdown").send_keys("before edit")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    edit_link = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.LINK_TEXT, "Edit"))
    )
    edit_link.click()
    textarea = driver.find_element(By.NAME, "body_markdown")
    textarea.clear()
    textarea.send_keys("after edit")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    assert "after edit" in driver.page_source
    assert "before edit" not in driver.page_source


@pytest.mark.usefixtures("selenium_driver", "base_url")
def test_edit_post_html_unchanged_on_no_change(selenium_driver, base_url):
    """Should preserve HTML if markdown is not changed on edit."""
    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={TEST_EMAIL}")
    driver.get(f"{base_url}/posts/new")
    driver.find_element(By.NAME, "title").send_keys("Edit No Change Test")
    driver.find_element(By.NAME, "body_markdown").send_keys("should not change")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    edit_link = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.LINK_TEXT, "Edit"))
    )
    edit_link.click()
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    assert "should not change" in driver.page_source


@pytest.mark.usefixtures("selenium_driver", "base_url")
def test_delete_post_removes_post(selenium_driver, base_url):
    """Should remove a post from the list after deletion by owner."""
    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={TEST_EMAIL}")
    driver.get(f"{base_url}/posts/new")
    driver.find_element(By.NAME, "title").send_keys("Delete Me")
    driver.find_element(By.NAME, "body_markdown").send_keys("Remove this post")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    del_link = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.LINK_TEXT, "Delete"))
    )
    del_link.click()
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "body"))
    )
    assert "Delete Me" not in driver.page_source
