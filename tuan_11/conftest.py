import pytest

from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from config.config import (
    CHROME_PROFILE,
    SCREENSHOT_DIR,
    WAIT_TIMEOUT
)


@pytest.fixture
def driver(request):

    SCREENSHOT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    options = Options()

    options.add_argument(
        f"--user-data-dir={CHROME_PROFILE}"
    )

    options.add_argument("--start-maximized")

    browser = webdriver.Chrome(options=options)

    yield browser

    if hasattr(request.node, "rep_call"):
        if request.node.rep_call.failed:

            filename = (
                request.node.name + ".png"
            )

            path = SCREENSHOT_DIR / filename

            browser.save_screenshot(str(path))

            print("Screenshot:", path)

    browser.quit()


@pytest.fixture
def wait(driver):
    from selenium.webdriver.support.ui import WebDriverWait

    return WebDriverWait(driver, WAIT_TIMEOUT)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield
    report = outcome.get_result()

    setattr(
        item,
        "rep_" + report.when,
        report
    )