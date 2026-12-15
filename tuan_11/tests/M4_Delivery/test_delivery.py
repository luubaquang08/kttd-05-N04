import pytest
from config.config import BASE_URL
from config.locators import M2_PRODUCT_DETAIL
from pages.cart_page import CartPage
from pages.delivery_page import DeliveryPage
from pages.product_detail_page import ProductDetailPage

PRODUCT_URL = (
    f"{BASE_URL}/thuc-pham-chuc-nang/"
    "vien-sui-kudos-vitamin-c-1000-mg-huong-chanh-20-v.html"
)
CART_URL = f"{BASE_URL}/gio-hang"


@pytest.fixture
def delivery_page(driver):
    detail_page = ProductDetailPage(driver)
    detail_page.open(PRODUCT_URL)
    detail_page.click(M2_PRODUCT_DETAIL["add_to_cart"])

    cart_page = CartPage(driver)
    cart_page.open(CART_URL)
    cart_page.go_to_delivery()

    return DeliveryPage(driver)


def test_delivery_receiver_displayed(delivery_page):
    assert delivery_page.verify_receiver()


def test_delivery_phone_displayed(delivery_page):
    assert delivery_page.verify_phone()


def test_delivery_address_displayed(delivery_page):
    assert delivery_page.verify_address()


def test_delivery_continue_checkout(delivery_page):
    delivery_page.continue_checkout()
    assert "nhathuoclongchau" in delivery_page.get_current_url()
