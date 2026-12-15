import pytest
from config.config import BASE_URL
from config.locators import M2_PRODUCT_DETAIL
from pages.cart_page import CartPage
from pages.product_detail_page import ProductDetailPage

PRODUCT_URL = (
    f"{BASE_URL}/thuc-pham-chuc-nang/"
    "vien-sui-kudos-vitamin-c-1000-mg-huong-chanh-20-v.html"
)
CART_URL = f"{BASE_URL}/gio-hang"


@pytest.fixture
def cart_with_product(driver):
    detail_page = ProductDetailPage(driver)
    detail_page.open(PRODUCT_URL)
    detail_page.click(M2_PRODUCT_DETAIL["add_to_cart"])
    cart_page = CartPage(driver)
    cart_page.open(CART_URL)
    return cart_page


def test_cart_product_displayed(cart_with_product):
    assert cart_with_product.verify_cart_product()


def test_cart_total_price_displayed(cart_with_product):
    total = cart_with_product.get_total_price()
    assert total != ""


def test_cart_update_quantity(cart_with_product):
    cart_with_product.update_quantity(2)
    total = cart_with_product.get_total_price()
    assert total != ""


def test_cart_go_to_delivery(cart_with_product):
    cart_with_product.go_to_delivery()
    assert "gio-hang" in cart_with_product.get_current_url() or "thanh-toan" in cart_with_product.get_current_url()


def test_cart_remove_product(cart_with_product):
    cart_with_product.remove_product()
    assert not cart_with_product.verify_cart_product()
