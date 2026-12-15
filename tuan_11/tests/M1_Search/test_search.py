import pytest

from config.config import BASE_URL
from pages.search_page import SearchPage


@pytest.fixture
def search_page(driver):

    driver.get(BASE_URL)

    return SearchPage(driver)


def test_search_input_visible(search_page):

    assert search_page.is_displayed(
        ("name", "search")
    )


def test_search_vitamin_c(search_page):

    search_page.search_product("Vitamin C")

    assert search_page.verify_product_exists(
        "Vitamin C"
    )


def test_search_existing_product(search_page):

    search_page.search_product("Vitamin C")

    assert search_page.verify_product_exists(
        "Viên sủi Vitamin C"
    )


def test_search_non_existing_product(search_page):

    search_page.search_product(
        "SanPhamKhongTonTai123456"
    )

    products = search_page.get_product_names()

    assert len(products) == 0