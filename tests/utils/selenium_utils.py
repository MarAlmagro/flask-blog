from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def cleanup_posts(driver, posts_url):
    while True:
        driver.get(posts_url)

        try:
            view_button = WebDriverWait(driver, 2).until(
                EC.element_to_be_clickable((By.LINK_TEXT, "View"))
            )
            view_button.click()

            # Wait for the "Delete Post" link and click it
            del_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "form[action*='/delete'] button[type='submit']"))
            )

            # disable confirm JS ("Are you sure you want to delete this post?")
            driver.execute_script("arguments[0].onsubmit = null;", del_button.find_element(By.XPATH, "./ancestor::form"))
            # Click the Delete Post button
            del_button.click()

            # After deletion, wait until the posts list (or home) has rendered
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "body"))
            )

        except Exception:
            break