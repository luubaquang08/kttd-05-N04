import pytest
from config.config import ALLOW_REAL_ORDER, BASE_URL
from config.locators import M2_PRODUCT_DETAIL
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.delivery_page import DeliveryPage
from pages.product_detail_page import ProductDetailPage

PRODUCT_URL = (
    f"{BASE_URL}/thuc-pham-chuc-nang/"
    "vien-sui-kudos-vitamin-c-1000-mg-huong-chanh-20-v.html"
)
CART_URL = f"{BASE_URL}/gio-hang"


@pytest.fixture
def checkout_page(driver):
    detail_page = ProductDetailPage(driver)
    detail_page.open(PRODUCT_URL)
    detail_page.click(M2_PRODUCT_DETAIL["add_to_cart"])

    cart_page = CartPage(driver)
    cart_page.open(CART_URL)
    cart_page.go_to_delivery()

    return CheckoutPage(driver)


def test_checkout_select_cod(checkout_page):
    checkout_page.select_cod()
    assert checkout_page.verify_cod_selected()


def test_checkout_total_price_displayed(checkout_page):
    total = checkout_page.get_total_price()
    assert total != ""


@pytest.mark.skipif(
    not ALLOW_REAL_ORDER,
    reason="ALLOW_REAL_ORDER is False; skipping real order placement",
)
def test_checkout_confirm_order(checkout_page):
    checkout_page.select_cod()
    checkout_page.confirm_order()
    order_id = checkout_page.get_order_id()
    assert order_id != ""
