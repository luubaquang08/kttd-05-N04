from config.locators import M2_PRODUCT_DETAIL
from pages.base_page import BasePage


class ProductDetailPage(BasePage):

    def get_product_name(self):
        return self.get_text(M2_PRODUCT_DETAIL["product_name"])

    def get_price(self):
        return self.get_text(M2_PRODUCT_DETAIL["price"])

    def get_original_price(self):
        return self.get_text(M2_PRODUCT_DETAIL["original_price"])

    def get_unit(self):
        return self.get_text(M2_PRODUCT_DETAIL["unit"])

    def get_quantity(self):
        element = self.find_visible(M2_PRODUCT_DETAIL["quantity"])
        return element.get_attribute("value")

    def change_quantity(self, quantity):
        element = self.find_visible(M2_PRODUCT_DETAIL["quantity"])
        element.clear()
        element.send_keys(str(quantity))

    def add_to_cart(self):
        self.click(M2_PRODUCT_DETAIL["add_to_cart"])

    def find_pharmacy(self):
        self.click(M2_PRODUCT_DETAIL["find_pharmacy"])