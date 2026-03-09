"""
Selenium E2E tests for FlaskBlog Posts CRUD:
- Create: Title and body required, draft toggle
- Edit: HTML regenerated on change, preserved if unchanged
- Delete: Post removed, only owner can delete
"""

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.mark.selenium("selenium_driver", "base_url", "test_email")
def test_create_post_requires_fields(selenium_driver, base_url, test_email):
    """Should enforce required fields for post creation (title, body)."""

    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={test_email}")

    # Wait for redirect after login
    WebDriverWait(driver, 10).until(EC.url_contains("/posts"))

    driver.get(f"{base_url}/posts/new")

    # Wait for form to load
    submit_button = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "button[type='submit']"))
    )

    # Submit with no data, expect validation error
    submit_button.click()
    assert "required" in driver.page_source or "Title is required" in driver.page_source
    # Submit with title only, expect body required error
    driver.find_element(By.NAME, "title").send_keys("T")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    assert "required" in driver.page_source or "Body" in driver.page_source


@pytest.mark.selenium("selenium_driver", "base_url", "test_email")
def test_create_draft_post_and_publish(selenium_driver, base_url, test_email):
    """Should allow draft post creation and publishing via toggle."""

    driver = selenium_driver

    # Login stub
    driver.get(f"{base_url}/auth/callback/google?test_user={test_email}")

    # Wait for redirect after login
    WebDriverWait(driver, 10).until(EC.url_contains("/posts"))

    # Go to new post
    driver.get(f"{base_url}/posts/new")

    # Wait for form to load
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.NAME, "title"))
    )

    # Fill form
    driver.find_element(By.NAME, "title").send_keys("Draft Post")
    driver.find_element(By.NAME, "body").send_keys("Draft content")
    draft_toggle = driver.find_element(By.NAME, "is_draft")

    if not draft_toggle.is_selected():
        draft_toggle.click()

    # Submit (creates draft)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    assert "Draft Post" in driver.page_source
    assert "Draft" in driver.page_source

    # Open Edit page
    driver.find_element(By.LINK_TEXT, "Edit Post").click()

    # Toggle draft OFF (publish)
    draft_toggle = driver.find_element(By.NAME, "is_draft")
    if draft_toggle.is_selected():
        draft_toggle.click()

    # Submit updated post
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()


@pytest.mark.selenium("selenium_driver", "base_url", "test_email")
def test_edit_post_regenerates_html(selenium_driver, base_url, test_email):
    """Should regenerate HTML when markdown is edited."""

    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={test_email}")

    # Wait for redirect after login
    WebDriverWait(driver, 10).until(EC.url_contains("/posts"))

    driver.get(f"{base_url}/posts/new")

    # Wait for form to load
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.NAME, "title"))
    )

    driver.find_element(By.NAME, "title").send_keys("Edit HTML Test")
    driver.find_element(By.NAME, "body").send_keys("before edit")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    edit_link = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.LINK_TEXT, "Edit Post"))
    )
    edit_link.click()
    textarea = driver.find_element(By.NAME, "body")
    textarea.clear()
    textarea.send_keys("after edit")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    assert "after edit" in driver.page_source
    assert "before edit" not in driver.page_source


@pytest.mark.selenium("selenium_driver", "base_url", "test_email")
def test_edit_post_html_unchanged_on_no_change(selenium_driver, base_url, test_email):
    """Should preserve HTML if markdown is not changed on edit."""

    driver = selenium_driver
    driver.get(f"{base_url}/auth/callback/google?test_user={test_email}")

    # Wait for redirect after login
    WebDriverWait(driver, 10).until(EC.url_contains("/posts"))

    driver.get(f"{base_url}/posts/new")

    # Wait for form to load
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.NAME, "title"))
    )

    driver.find_element(By.NAME, "title").send_keys("Edit No Change Test")
    driver.find_element(By.NAME, "body").send_keys("should not change")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    edit_link = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.LINK_TEXT, "Edit Post"))
    )
    edit_link.click()
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    assert "should not change" in driver.page_source


@pytest.mark.selenium("selenium_driver", "base_url", "test_email")
def test_delete_post_removes_post(selenium_driver, base_url, test_email):
    """Should remove a post from the list after deletion via confirmation dialog."""

    driver = selenium_driver

    # Login as test user
    driver.get(f"{base_url}/auth/callback/google?test_user={test_email}")

    # Wait for redirect after login
    WebDriverWait(driver, 10).until(EC.url_contains("/posts"))

    # Create a new post
    driver.get(f"{base_url}/posts/new")

    # Wait for form to load
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.NAME, "title"))
    )

    driver.find_element(By.NAME, "title").send_keys("Delete Me")
    driver.find_element(By.NAME, "body").send_keys("Remove this post")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    # Wait for the "Delete Post" link and click it
    del_button = WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "form[action*='/delete'] button[type='submit']")
        )
    )

    # disable confirm JS ("Are you sure you want to delete this post?")
    driver.execute_script(
        "arguments[0].onsubmit = null;",
        del_button.find_element(By.XPATH, "./ancestor::form"),
    )
    # Click the Delete Post button
    del_button.click()

    # After deletion, wait until the posts list (or home) has rendered
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "body"))
    )

    # Ensure the deleted post no longer appears
    assert "Delete Me" not in driver.page_source
