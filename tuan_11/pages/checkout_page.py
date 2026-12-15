from pages.base_page import BasePage
from config.locators import M5_CHECKOUT


class CheckoutPage(BasePage):

    def select_cod(self):

        self.click(
            M5_CHECKOUT["cod_option"]
        )

    def verify_cod_selected(self):

        return self.get_attribute(
            M5_CHECKOUT["cod_option"],
            "aria-checked"
        ) == "true"

    def get_total_price(self):

        return self.get_text(
            M5_CHECKOUT["total_price"]
        )

    def confirm_order(self):

        self.click(
            M5_CHECKOUT["confirm_order"]
        )

    def get_order_id(self):

        return self.get_text(
            M5_CHECKOUT["order_id"]
        )