from pages.base_page import BasePage
from config.locators import M4_DELIVERY


class DeliveryPage(BasePage):

    def verify_receiver(self):

        return self.is_displayed(
            M4_DELIVERY["receiver_name"]
        )

    def verify_phone(self):

        return self.is_displayed(
            M4_DELIVERY["receiver_phone"]
        )

    def verify_address(self):

        return self.is_displayed(
            M4_DELIVERY["delivery_address"]
        )

    def continue_checkout(self):

        self.click(
            M4_DELIVERY["continue_button"]
        )