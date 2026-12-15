from config.config import BASE_URL


def test_login_session(driver):

    driver.get(BASE_URL)

    assert "longchau" in driver.current_url.lower()

    print("Website:", driver.current_url)
    print("Title:", driver.title)

    # Không tự động đăng nhập lại.
    # Kiểm tra trạng thái đăng nhập thực tế
    # sẽ bổ sung selector sau khi kiểm tra DOM.