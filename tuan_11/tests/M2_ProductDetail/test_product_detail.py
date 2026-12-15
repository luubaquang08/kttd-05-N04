import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

PRODUCT_URL = (
    "https://nhathuoclongchau.com.vn/thuc-pham-chuc-nang/"
    "vien-sui-kudos-vitamin-c-1000-mg-huong-chanh-20-v.html"
)


@pytest.fixture
def product_page(driver):
    driver.get(PRODUCT_URL)
    return driver


def test_product_detail_page_load(product_page):
    assert "nhathuoclongchau" in product_page.current_url


def test_product_name_displayed(product_page):
    name = WebDriverWait(product_page, 20).until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "[data-test='product_name']")
        )
    )

    assert "Vitamin C" in name.text


def test_product_price_displayed(product_page):
    price = WebDriverWait(product_page, 20).until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "[data-test='price']")
        )
    )

    assert price.text.strip() != ""


def test_product_original_price_displayed(product_page):
    price = WebDriverWait(product_page, 20).until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "[data-test='strike_price']")
        )
    )

    assert price.text.strip() != ""


def test_product_quantity_default(product_page):
    elements = product_page.find_elements(
        By.CSS_SELECTOR,
        "input[type='number'].text-center"
    )

    visible_inputs = [
        element for element in elements
        if element.is_displayed()
    ]

    assert visible_inputs
    assert visible_inputs[0].get_attribute("value") == "1"