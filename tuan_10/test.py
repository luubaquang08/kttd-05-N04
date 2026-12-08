import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By


@pytest.fixture
def driver():
    options = Options()
    drv = webdriver.Remote(command_executor="http://127.0.0.1:4444", options=options)
    drv.implicitly_wait(10)
    yield drv
    drv.quit()


# Cách 1: Dùng thuộc tính .shadow_root của Selenium 4
def test_shadow_dom_with_shadow_root(driver):
    driver.get("https://the-internet.herokuapp.com/shadowdom")

    # 1. Tìm tất cả các thẻ chủ (shadow host) <my-paragraph> bằng CSS Selector
    hosts = driver.find_elements(By.CSS_SELECTOR, "my-paragraph")
    assert len(hosts) == 2

    # 2. Truy cập vào shadow_root của phần tử đầu tiên và lấy text
    shadow_root_1 = hosts[0].shadow_root
    text_1 = shadow_root_1.find_element(By.CSS_SELECTOR, "slot").text
    assert "My default text" in text_1

    # 3. Truy cập vào shadow_root của phần tử thứ hai
    shadow_root_2 = hosts[1].shadow_root
    items = shadow_root_2.find_elements(By.CSS_SELECTOR, "slot")
    assert len(items) >= 1


# Cách 2: Dùng execute_script của Remote WebDriver để lấy shadowRoot
def test_shadow_dom_with_execute_script(driver):
    driver.get("https://the-internet.herokuapp.com/shadowdom")

    # Dùng JavaScript lấy trực tiếp shadowRoot của thẻ <my-paragraph> đầu tiên
    host = driver.find_element(By.CSS_SELECTOR, "my-paragraph")
    shadow_root = driver.execute_script("return arguments[0].shadowRoot", host)

    # Tìm phần tử bên trong shadow_root vừa lấy được và đọc .text
    noi_dung = shadow_root.find_element(By.CSS_SELECTOR, "p").text
    assert "Let's have some different text!" in noi_dung