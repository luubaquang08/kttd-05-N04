from config.config import ALLOW_REAL_ORDER, BASE_URL, SEARCH_KEYWORD
from config.locators import M1_SEARCH, M2_PRODUCT_DETAIL
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.delivery_page import DeliveryPage
from pages.product_detail_page import ProductDetailPage
from pages.search_page import SearchPage


def test_e2e_purchase_flow(driver):
    # 1. M1 - Search
    search_page = SearchPage(driver)
    search_page.open(BASE_URL)
    search_page.search_product(SEARCH_KEYWORD)
    products = search_page.find_all(M1_SEARCH["product_links"])
    assert len(products) > 0
    products[0].click()

    # 2. M2 - Product Detail
    detail_page = ProductDetailPage(driver)
    assert detail_page.get_name() != ""
    detail_page.click(M2_PRODUCT_DETAIL["add_to_cart"])

    # 3. M3 - Cart
    cart_page = CartPage(driver)
    cart_page.open(f"{BASE_URL}/gio-hang")
    assert cart_page.verify_cart_product()
    assert cart_page.get_total_price() != ""
    cart_page.go_to_delivery()

    # 4. M4 - Delivery
    delivery_page = DeliveryPage(driver)
    assert delivery_page.verify_receiver()
    assert delivery_page.verify_phone()
    assert delivery_page.verify_address()

    # 5. M5 - Checkout
    checkout_page = CheckoutPage(driver)
    checkout_page.select_cod()
    assert checkout_page.verify_cod_selected()
    assert checkout_page.get_total_price() != ""

    if ALLOW_REAL_ORDER:
        checkout_page.confirm_order()
        assert checkout_page.get_order_id() != ""
