from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]

BASE_URL = "https://nhathuoclongchau.com.vn"

CHROME_PROFILE = ROOT_DIR / "chrome-profile"

SCREENSHOT_DIR = ROOT_DIR / "screenshots"

REPORT_DIR = ROOT_DIR / "reports"

WAIT_TIMEOUT = 20

SEARCH_KEYWORD = "Vitamin C"

TEST_MODE = True

ALLOW_REAL_ORDER = False

PAYMENT_METHOD = "Thanh toán khi nhận hàng"