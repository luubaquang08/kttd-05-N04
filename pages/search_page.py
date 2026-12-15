from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage
from config.locators import M1_SEARCH


class SearchPage(BasePage):

    def search_product(self, keyword):

        search = self.find(
            M1_SEARCH["search_input"]
        )

        search.clear()
        search.send_keys(keyword)
        search.send_keys(Keys.ENTER)

    def get_search_keyword(self):

        return self.get_attribute(
            M1_SEARCH["search_input"],
            "value"
        )

    def get_product_names(self):

        products = self.find_all(
            M1_SEARCH["product_links"]
        )

        return [
            product.text.strip()
            for product in products
            if product.text.strip()
        ]

    def verify_product_exists(self, keyword):

        products = self.get_product_names()

        return any(
            keyword.lower() in name.lower()
            for name in products
        )

    def select_product(self, product_name):

        locator = (
            By.XPATH,
            "//a[contains(@class,'block px-2') "
            "and contains(normalize-space(.), "
            f"{self._xpath_literal(product_name)})]"
        )

        self.click(locator)

    @staticmethod
    def _xpath_literal(value):

        if "'" not in value:
            return f"'{value}'"

        if '"' not in value:
            return f'"{value}"'

        parts = value.split("'")

        return "concat(" + ", \"'\", ".join(
            f"'{part}'" for part in parts
        ) + ")"