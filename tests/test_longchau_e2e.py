import os
import re
import time
from datetime import datetime
import pytest
from selenium import webdriver
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    StaleElementReferenceException,
)


class Config:
    BASE_URL = "https://nhathuoclongchau.com.vn"
    TIMEOUT = 15
    KEYWORD = "Panadol"
    INVALID_VOUCHER = "LONGCHAUFAKE999"
    DRY_RUN = True


class Locators:
    POPUP_CLOSE = [
        (By.CSS_SELECTOR, "button[aria-label='Close'], button[aria-label='Đóng']"),
        (By.XPATH, "//button[contains(., 'Đóng') or contains(., 'Bỏ qua')]"),
    ]
    SEARCH_TRIGGER = (
        By.XPATH,
        "//input[contains(@placeholder, 'Tìm') or contains(@placeholder, 'tìm') or @type='search']"
        " | //*[contains(text(), 'Tìm tên thuốc') or contains(text(), 'Tìm kiếm')]",
    )
    ADD_TO_CART_BTN = (
        By.XPATH,
        "//button[contains(., 'Chọn mua') or contains(., 'Thêm vào giỏ')]",
    )
    FIRST_QTY_INPUT = (
        By.XPATH,
        "(//input[@type='number' or @inputmode='numeric' or @type='text'][string-length(@value) > 0 and string-length(@value) <= 3])[1]",
    )
    TOTAL_AMOUNT = (
        By.XPATH,
        "(//*[contains(text(), 'Thành tiền') or contains(text(), 'Tổng tiền') or contains(text(), 'Tạm tính')]/..//*[contains(text(), 'đ')])[last()]",
    )
    CHECKOUT_BTN = (By.XPATH, "//button[contains(., 'Mua hàng') or contains(., 'Đặt hàng')]")


class WebHelper:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(
            driver,
            timeout=Config.TIMEOUT,
            ignored_exceptions=(StaleElementReferenceException,),
        )

    def dismiss_popup(self):
        short_wait = WebDriverWait(self.driver, 2)
        for locator in Locators.POPUP_CLOSE:
            try:
                btn = short_wait.until(EC.element_to_be_clickable(locator))
                btn.click()
                break
            except TimeoutException:
                continue

    def parse_vnd(self, text):
        if not text or "miễn phí" in text.lower():
            return 0
        digits = re.sub(r"[^\d]", "", text)
        return int(digits) if digits else 0

    def get_visible_qty_input(self):
        inputs = self.driver.find_elements(
            By.XPATH,
            "//input[@type='number' or @inputmode='numeric' or @type='text'][string-length(@value) > 0 and string-length(@value) <= 3]",
        )
        for inp in inputs:
            if inp.is_displayed():
                return inp
        return inputs[0] if inputs else None

    def get_qty(self, locator=None):
        inp = self.get_visible_qty_input()
        if not inp:
            return 0
        val = inp.get_attribute("value")
        return int(val) if val and val.isdigit() else 0

    def wait_qty_equals(self, locator, expected_qty):
        self.wait.until(lambda d: self.get_qty(locator) == expected_qty)

    def capture_step(self, step_name):
        """Chụp màn hình lưu bằng chứng sau mỗi giai đoạn (M1 -> M5)."""
        os.makedirs("screenshots", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        img_path = f"screenshots/PASS_{step_name}_{timestamp}.png"
        try:
            self.driver.save_screenshot(img_path)
            print(f"[EVIDENCE] Đã chụp ảnh giai đoạn '{step_name}': {img_path}")
        except Exception as e:
            print(f"[EVIDENCE] Không thể chụp ảnh '{step_name}': {e}")


@pytest.fixture(scope="function")
def browser():
    options = FirefoxOptions()
    snap_bin = "/snap/firefox/current/usr/lib/firefox/firefox"
    if os.path.exists(snap_bin):
        options.binary_location = snap_bin

    options.page_load_strategy = "normal"
    options.set_preference("dom.webdriver.enabled", False)
    options.set_preference("useAutomationExtension", False)
    options.set_preference("dom.webnotifications.enabled", False)
    options.set_preference(
        "general.useragent.override",
        "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0",
    )

    drv = webdriver.Firefox(options=options)
    drv.set_window_size(1366, 768)
    drv.set_page_load_timeout(30)
    drv.implicitly_wait(0)
    yield drv
    try:
        drv.quit()
    except Exception:
        pass


def test_TC_E2E_01_longchau_single_flow(browser):
    helper = WebHelper(browser)
    current_step = "Khởi tạo"

    try:
        # ------------------------------------------------------------------
        # CHẶNG 1 (M1): MỞ TRANG CHỦ & TÌM KIẾM GỢI Ý TỨC THÌ
        # ------------------------------------------------------------------
        current_step = "M1_Tim_kiem_san_pham"
        browser.get(Config.BASE_URL)
        time.sleep(3.0)
        helper.dismiss_popup()
        browser.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
        time.sleep(0.5)

        print(f"\n[DEBUG] Title: {browser.title} | URL: {browser.current_url}")

        triggers = browser.find_elements(*Locators.SEARCH_TRIGGER)
        if triggers:
            browser.execute_script("arguments[0].click();", triggers[0])
            time.sleep(0.8)
            active_el = browser.switch_to.active_element
            if active_el and active_el.tag_name.lower() == "input":
                for ch in Config.KEYWORD:
                    active_el.send_keys(ch)
                    time.sleep(0.08)
                time.sleep(2.5)

        all_links = browser.find_elements(
            By.XPATH, "//a[contains(@href, '.html') and not(ancestor::footer)]"
        )
        target_link = None
        for a in all_links:
            try:
                href = a.get_attribute("href") or ""
                txt = (a.text or "").strip()
                if "nhathuoclongchau.com.vn/" in href and len(txt) > 5 and a.is_displayed():
                    target_link = a
                    print(f"[DEBUG M1] Click trực tiếp vào SP: {href}")
                    break
            except Exception:
                continue

        assert target_link is not None, "[M1] Không tìm thấy thẻ sản phẩm hiển thị để click."
        browser.execute_script("arguments[0].scrollIntoView({block: 'center'});", target_link)
        time.sleep(0.5)
        helper.capture_step("M1_Tim_kiem_goi_y")
        browser.execute_script("arguments[0].click();", target_link)
        time.sleep(3.5)

        # ------------------------------------------------------------------
        # CHẶNG 2 (M2): CHI TIẾT SẢN PHẨM & THÊM VÀO GIỎ HÀNG
        # ------------------------------------------------------------------
        current_step = "M2_Them_vao_gio_hang"
        print(f"[DEBUG M2] Title sau click: {browser.title} | URL: {browser.current_url}")

        if "Attention Required" in browser.title or "Cloudflare" in browser.title:
            print("[DEBUG M2] Trang chi tiết bị Cloudflare chặn -> Quay lại trang chủ bấm Quick-Add 'Chọn mua'")
            browser.back()
            time.sleep(3.0)

        btns = browser.find_elements(*Locators.ADD_TO_CART_BTN)
        assert len(btns) > 0, f"[M2] Không tìm thấy nút 'Chọn mua' (Title: {browser.title})."

        print(f"[DEBUG M2] Bấm nút mua: '{btns[0].text.strip()}'")
        browser.execute_script("arguments[0].scrollIntoView({block: 'center'});", btns[0])
        time.sleep(0.5)
        browser.execute_script("arguments[0].click();", btns[0])
        time.sleep(2.5)

        modal_btns = browser.find_elements(
            By.XPATH, "//*[@role='dialog']//button[contains(., 'Chọn mua') or contains(., 'Xác nhận')]"
        )
        if modal_btns:
            browser.execute_script("arguments[0].click();", modal_btns[0])
            time.sleep(2.0)
        helper.capture_step("M2_Them_vao_gio_hang")

        # ------------------------------------------------------------------
        # CHẶNG 3 (M3): GIỎ HÀNG — TĂNG SỐ LƯỢNG & KIỂM TRA TỔNG TIỀN
        # ------------------------------------------------------------------
        current_step = "M3_Kiem_tra_gio_hang"
        cart_triggers = browser.find_elements(
            By.XPATH,
            "//header//*[contains(text(), 'Giỏ hàng')]/ancestor::*[self::a or self::button][1]"
            " | //a[contains(@href, 'gio-hang')]"
            " | //header//button[contains(., 'Giỏ')]",
        )
        assert len(cart_triggers) > 0, "[M3] Không tìm thấy biểu tượng Giỏ hàng trên thanh Header."
        browser.execute_script("arguments[0].click();", cart_triggers[0])
        helper.wait.until(lambda d: "gio-hang" in d.current_url)
        helper.wait.until(EC.presence_of_element_located(Locators.FIRST_QTY_INPUT))
        print(f"[DEBUG M3] Title sau khi mở Giỏ hàng: {browser.title} | URL: {browser.current_url}")

        def get_visible_total():
            els = browser.find_elements(*Locators.TOTAL_AMOUNT)
            for el in els:
                if el.is_displayed():
                    val = helper.parse_vnd(el.text)
                    if val > 0:
                        return val
            return 0

        qty_before = helper.get_qty(Locators.FIRST_QTY_INPUT)
        total_before = get_visible_total()
        print(f"[DEBUG M3] SL ban đầu: {qty_before} | Tổng tiền ban đầu: {total_before}đ")
        assert qty_before >= 1 and total_before > 0, "[M3] Giỏ hàng không hiển thị đúng SL/tổng tiền."

        qty_inp = helper.get_visible_qty_input()
        assert qty_inp is not None, "[M3] Không tìm thấy ô số lượng hiển thị trên Desktop."
        plus_btn = qty_inp.find_element(By.XPATH, "following-sibling::button[1]")
        browser.execute_script("arguments[0].scrollIntoView({block: 'center'});", plus_btn)
        browser.execute_script("arguments[0].click();", plus_btn)
        helper.wait_qty_equals(Locators.FIRST_QTY_INPUT, qty_before + 1)

        helper.wait.until(lambda d: get_visible_total() > total_before)
        total_after = get_visible_total()
        print(f"[DEBUG M3] SL sau tăng: {helper.get_qty()} | Tổng tiền sau tăng: {total_after}đ")
        assert total_after > total_before, f"[M3] Tổng tiền không tăng (trước: {total_before}, sau: {total_after})."

        # Đóng banner Cookie nếu xuất hiện
        for cb in browser.find_elements(By.XPATH, "//button[contains(., 'Chấp nhận tất cả')]"):
            if cb.is_displayed():
                browser.execute_script("arguments[0].click();", cb)
                time.sleep(0.5)
        assert total_after > total_before, f"[M3] Tổng tiền không tăng (trước: {total_before}, sau: {total_after})."
        helper.capture_step("M3_Cap_nhat_gio_hang")

        # ------------------------------------------------------------------
        # CHẶNG 4 (M4): KIỂM TRA ÁP DỤNG MÃ ƯU ĐÃI / VOUCHER KHÔNG HỢP LỆ
        # ------------------------------------------------------------------
        current_step = "M4_Kiem_tra_Voucher_Uu_dai"
        promo_btns = [
            b
            for b in browser.find_elements(By.XPATH, "//button[contains(., 'ưu đãi')]")
            if b.is_displayed()
        ]
        assert len(promo_btns) > 0, "[M4] Không tìm thấy nút mở Ưu đãi trên Giỏ hàng."
        print(f"[DEBUG M4] Bấm nút: '{promo_btns[0].text.strip()}'")
        browser.execute_script("arguments[0].click();", promo_btns[0])
        time.sleep(2.0)

        voucher_inputs = []
        for inp in browser.find_elements(By.XPATH, "//input[not(ancestor::header)]"):
            if inp.is_displayed():
                val = (inp.get_attribute("value") or "").strip()
                if not val.isdigit():
                    voucher_inputs.append(inp)

        if voucher_inputs:
            v_input = voucher_inputs[0]
            v_input.clear()
            for ch in Config.INVALID_VOUCHER:
                v_input.send_keys(ch)
                time.sleep(0.05)
            time.sleep(0.5)

            apply_btns = [
                b
                for b in browser.find_elements(By.XPATH, "//button[contains(., 'Áp dụng') or contains(., 'Xác nhận')]")
                if b.is_displayed()
            ]
            if apply_btns:
                browser.execute_script("arguments[0].click();", apply_btns[0])
                time.sleep(1.5)

            dialogs = [d for d in browser.find_elements(By.XPATH, "//*[@role='dialog']") if d.is_displayed()]
            check_text = dialogs[-1].text if dialogs else browser.find_element(By.TAG_NAME, "body").text
            print(f"[DEBUG M4] Phản hồi sau nhập voucher giả: {check_text.replace(chr(10), ' | ')[:200]}")
        else:
            dialogs = [d for d in browser.find_elements(By.XPATH, "//*[@role='dialog']") if d.is_displayed()]
            modal_info = dialogs[-1].text.replace(chr(10), " | ")[:150] if dialogs else "Không mở modal nhập tay"
            print(f"[DEBUG M4] Giao diện ưu đãi không mở ô nhập tay ({modal_info})")

        total_after_voucher = get_visible_total()
        print(f"[DEBUG M4] Xác minh toàn vẹn giá trị đơn hàng: {total_after_voucher}đ == {total_after}đ")
        assert total_after_voucher == total_after, "[M4] Tổng tiền đơn hàng bị thay đổi bất thường!"

        # Đóng dứt điểm ngăn/drawer Ưu đãi (click nút X hoặc click vùng backdrop bên trái màn hình)
        close_btns = [
            b
            for b in browser.find_elements(By.XPATH, "//button[@aria-label='Close' or @aria-label='Đóng'] | //*[@role='dialog']//button")
            if b.is_displayed() and not b.text.strip()
        ]
        if close_btns:
            browser.execute_script("arguments[0].click();", close_btns[-1])
        else:
            browser.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
            # Click góc trái trên (x=50, y=200) để tắt backdrop drawer nếu ESC không đóng
            browser.execute_script("var el = document.elementFromPoint(50, 200); if (el) el.click();")
        time.sleep(1.0)
        assert total_after_voucher == total_after, "[M4] Tổng tiền đơn hàng bị thay đổi bất thường!"
        helper.capture_step("M4_Kiem_tra_Voucher")

        # ------------------------------------------------------------------
        # CHẶNG 5 (M5): TIẾN HÀNH MUA HÀNG & KIỂM TRA CHỐT CHẶN XÁC THỰC OTP
        # ------------------------------------------------------------------
        current_step = "M5_Xac_thuc_Checkout"

        for cb in browser.find_elements(By.XPATH, "//button[contains(., 'Chấp nhận tất cả')]"):
            if cb.is_displayed():
                browser.execute_script("arguments[0].click();", cb)
                time.sleep(0.3)

        checkout_btns = [b for b in browser.find_elements(*Locators.CHECKOUT_BTN) if b.is_displayed()]
        assert len(checkout_btns) > 0, "[M5] Không tìm thấy nút 'Mua hàng'."
        print(f"[DEBUG M5] Chuẩn bị bấm '{checkout_btns[0].text.strip()}' | enabled={checkout_btns[0].is_enabled()}")
        browser.execute_script("arguments[0].scrollIntoView({block: 'center'});", checkout_btns[0])
        time.sleep(0.5)

        try:
            checkout_btns[0].click()
        except Exception as e:
            print(f"[DEBUG M5] Native click bị chặn ({type(e).__name__}) -> Tắt overlay và dùng JS click")
            browser.execute_script("var el = document.elementFromPoint(50, 200); if (el) el.click();")
            time.sleep(0.5)
            browser.execute_script("arguments[0].click();", checkout_btns[0])

        time.sleep(2.0)
        phones_now = [i for i in browser.find_elements(By.XPATH, "//input[@type='tel' or contains(@placeholder, 'số điện thoại')]") if i.is_displayed()]
        if "gio-hang" in browser.current_url and not phones_now:
            chks = browser.find_elements(By.XPATH, "//input[@type='checkbox']")
            if chks:
                browser.execute_script("arguments[0].click();", chks[0])
                time.sleep(0.5)
            browser.execute_script("arguments[0].click();", checkout_btns[0])

        def checkout_progressed(drv):
            if "gio-hang" not in drv.current_url:
                return "PAGE_REDIRECT"
            phones = [
                i for i in drv.find_elements(By.XPATH, "//input[@type='tel' or contains(@placeholder, 'số điện thoại')]")
                if i.is_displayed()
            ]
            if phones:
                return "OTP_MODAL"
            return False

        state = helper.wait.until(checkout_progressed)
        print(f"[DEBUG M5] Trạng thái sau bấm Mua hàng: {state} | URL: {browser.current_url}")

        if state == "OTP_MODAL":
            phone_inputs = [
                i for i in browser.find_elements(By.XPATH, "//input[@type='tel' or contains(@placeholder, 'số điện thoại')]")
                if i.is_displayed()
            ]
            phone_inputs[0].clear()
            phone_inputs[0].send_keys("0987654321")
            time.sleep(0.5)

            cont_btns = [
                b for b in browser.find_elements(By.XPATH, "//button[normalize-space()='Tiếp tục']") if b.is_displayed()
            ]
            assert len(cont_btns) > 0 and cont_btns[0].is_enabled(), "[M5] Nút 'Tiếp tục' không kích hoạt sau khi nhập SĐT."
            helper.capture_step("M5_Modal_Xac_thuc_OTP")
            if not Config.DRY_RUN:
                cont_btns[0].click()
        else:
            helper.capture_step("M5_Trang_Thanh_toan")
        # Kiểm tra nếu chưa thấy modal SĐT hay chuyển trang -> có thể sản phẩm chưa được tích -> tích checkbox và bấm lại
        phones_now = [i for i in browser.find_elements(By.XPATH, "//input[@type='tel' or contains(@placeholder, 'số điện thoại')]") if i.is_displayed()]
        if "gio-hang" in browser.current_url and not phones_now:
            print("[DEBUG M5] Chưa thấy modal OTP -> Tích chọn sản phẩm trong giỏ và bấm Mua hàng lại")
            chks = browser.find_elements(By.XPATH, "//input[@type='checkbox']")
            if chks:
                browser.execute_script("arguments[0].click();", chks[0])
                time.sleep(0.5)
            browser.execute_script("arguments[0].click();", checkout_btns[0])

        def checkout_progressed(drv):
            if "gio-hang" not in drv.current_url:
                return "PAGE_REDIRECT"
            phones = [
                i for i in drv.find_elements(By.XPATH, "//input[@type='tel' or contains(@placeholder, 'số điện thoại')]")
                if i.is_displayed()
            ]
            if phones:
                return "OTP_MODAL"
            return False

        state = helper.wait.until(checkout_progressed)
        print(f"[DEBUG M5] Trạng thái sau bấm Mua hàng: {state} | URL: {browser.current_url}")

        if state == "OTP_MODAL":
            phone_inputs = [
                i for i in browser.find_elements(By.XPATH, "//input[@type='tel' or contains(@placeholder, 'số điện thoại')]")
                if i.is_displayed()
            ]
            phone_inputs[0].clear()
            phone_inputs[0].send_keys("0987654321")
            time.sleep(0.5)

            cont_btns = [
                b for b in browser.find_elements(By.XPATH, "//button[normalize-space()='Tiếp tục']") if b.is_displayed()
            ]
            assert len(cont_btns) > 0 and cont_btns[0].is_enabled(), "[M5] Nút 'Tiếp tục' không kích hoạt sau khi nhập SĐT."
            print("[DEBUG M5] Đã nhập SĐT kiểm thử & xác nhận nút 'Tiếp tục' sẵn sàng gửi OTP -> Dừng an toàn (DRY_RUN=True).")
            if not Config.DRY_RUN:
                cont_btns[0].click()
        else:
            print("[DEBUG M5] Đã chuyển sang trang Thanh toán thành công -> Dừng an toàn trước khi tạo đơn thật (DRY_RUN=True).")

    except Exception:
        os.makedirs("screenshots", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        img_path = f"screenshots/FAIL_{current_step}_{timestamp}.png"
        try:
            browser.save_screenshot(img_path)
            print(f"\n[EVIDENCE] Dừng tại chặng '{current_step}' — Đã lưu ảnh tại: {img_path}")
        except Exception:
            print(f"\n[EVIDENCE] Dừng tại chặng '{current_step}' (Không chụp được ảnh).")
        raise