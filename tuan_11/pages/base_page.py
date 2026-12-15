from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


class BasePage:

    def __init__(self, driver, timeout=20):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open(self, url):
        self.driver.get(url)

    def find(self, locator):
        return self.wait.until(
            EC.visibility_of_element_located(locator)
        )

    def find_all(self, locator):
        return self.wait.until(
            EC.presence_of_all_elements_located(locator)
        )

    def click(self, locator):
        element = self.wait.until(
            EC.element_to_be_clickable(locator)
        )
        element.click()

    def type_text(self, locator, value):
        element = self.find(locator)
        element.clear()
        element.send_keys(value)

    def get_text(self, locator):
        return self.find(locator).text.strip()

    def is_displayed(self, locator):
        try:
            return self.find(locator).is_displayed()
        except TimeoutException:
            return False

    def get_attribute(self, locator, attribute):
        return self.find(locator).get_attribute(attribute)

    def wait_url_contains(self, value):
        self.wait.until(
            EC.url_contains(value)
        )

    def get_current_url(self):
        return self.driver.current_url

    def get_title(self):
        return self.driver.title
    def find_visible(self, locator):
        elements = self.driver.find_elements(*locator)

        for element in elements:
            if element.is_displayed():
                return element

        raise Exception(f"Không tìm thấy phần tử đang hiển thị: {locator}")