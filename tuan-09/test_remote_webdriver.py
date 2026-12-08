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


# 1. Test Basic Auth (Xác thực cơ bản)
def test_basic_auth(driver):
    # Truyền user:pass trực tiếp vào URL theo đúng yêu cầu đề bài
    url = "https://admin:admin@the-internet.herokuapp.com/basic_auth"
    driver.get(url)

    # Kiểm tra các thuộc tính trang (title, current_url, page_source)
    assert driver.title == "The Internet"
    assert "the-internet.herokuapp.com/basic_auth" in driver.current_url
    assert "Basic Auth" in driver.page_source

    # Tìm phần tử và kiểm tra nội dung chữ (.text)
    thong_bao = driver.find_element(By.TAG_NAME, "p").text
    assert "Congratulations! You must have the proper credentials." in thong_bao


# 2. Test Digest Auth (Xác thực Digest)
def test_digest_auth(driver):
    url = "https://admin:admin@the-internet.herokuapp.com/digest_auth"
    driver.get(url)

    assert driver.title == "The Internet"
    assert "the-internet.herokuapp.com/digest_auth" in driver.current_url
    assert "Digest Auth" in driver.page_source

    thong_bao = driver.find_element(By.TAG_NAME, "p").text
    assert "Congratulations! You must have the proper credentials." in thong_bao


# 3. Test kết hợp History & Location (3.6: get, back, forward, current_url)
def test_auth_navigation_history(driver):
    driver.get("https://admin:admin@the-internet.herokuapp.com/basic_auth")
    assert "/basic_auth" in driver.current_url

    driver.get("https://admin:admin@the-internet.herokuapp.com/digest_auth")
    assert "/digest_auth" in driver.current_url

    # Lùi lại trang Basic Auth
    driver.back()
    assert "/basic_auth" in driver.current_url

    # Tiến tới trang Digest Auth
    driver.forward()
    assert "/digest_auth" in driver.current_url