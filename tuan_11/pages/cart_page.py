from pages.base_page import BasePage
from config.locators import M3_CART


class CartPage(BasePage):

    def verify_cart_product(self):

        return self.is_displayed(
            M3_CART["product_item"]
        )

    def update_quantity(self, quantity):

        self.type_text(
            M3_CART["quantity"],
            str(quantity)
        )

    def remove_product(self):

        self.click(
            M3_CART["remove_button"]
        )

    def get_total_price(self):

        return self.get_text(
            M3_CART["total_price"]
        )

    def go_to_delivery(self):

        self.click(
            M3_CART["checkout_button"]
        )