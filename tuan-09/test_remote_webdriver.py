"""Unit tests for selenium.webdriver.remote.webdriver (Section 7.19 Remote WebDriver)."""

import base64
import io
import zipfile
from unittest.mock import MagicMock

import pytest
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.common.options import BaseOptions
from selenium.webdriver.common.print_page_options import PrintOptions
from selenium.webdriver.common.virtual_authenticator import VirtualAuthenticatorOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.remote.command import Command
from selenium.webdriver.remote.file_detector import LocalFileDetector, UselessFileDetector
from selenium.webdriver.remote.remote_connection import RemoteConnection
from selenium.webdriver.remote.switch_to import SwitchTo
from selenium.webdriver.remote.webdriver import (
    BaseWebDriver,
    WebDriver,
    create_matches,
    get_remote_connection,
)
from selenium.webdriver.remote.webelement import WebElement


def _make_zip_b64(filename: str, content: bytes) -> str:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(filename, content)
    return base64.b64encode(buf.getvalue()).decode("ascii")


@pytest.fixture
def mock_executor():
    """Return a mocked RemoteConnection that simulates WebDriver wire responses."""
    executor = MagicMock(spec=RemoteConnection)
    executor.w3c = True

    def _execute(command, params=None):
        params = params or {}
        responses = {
            Command.NEW_SESSION: {
                "value": {
                    "sessionId": "session-123",
                    "capabilities": {"browserName": "chrome", "browserVersion": "120.0"},
                }
            },
            Command.GET_CURRENT_URL: {"value": "https://example.com/dashboard"},
            Command.GET_TITLE: {"value": "Example Title"},
            Command.GET_PAGE_SOURCE: {"value": "<html><body>Hello</body></html>"},
            Command.FIND_ELEMENT: {"value": {"element-6066-11e4-a52e-4f735466cecf": "elem-1"}},
            Command.FIND_ELEMENTS: {
                "value": [
                    {"element-6066-11e4-a52e-4f735466cecf": "elem-1"},
                    {"element-6066-11e4-a52e-4f735466cecf": "elem-2"},
                ]
            },
            Command.GET_ALL_COOKIES: {"value": [{"name": "foo", "value": "bar"}]},
            Command.GET_COOKIE: {"value": {"name": "foo", "value": "bar"}},
            Command.W3C_EXECUTE_SCRIPT: {"value": "Example Title"},
            Command.W3C_EXECUTE_SCRIPT_ASYNC: {"value": "timeout"},
            Command.SCREENSHOT: {"value": base64.b64encode(b"fake-png-bytes").decode("ascii")},
            Command.PRINT_PAGE: {"value": "JVBERi0xLjQK"},
            Command.W3C_GET_CURRENT_WINDOW_HANDLE: {"value": "win-1"},
            Command.W3C_GET_WINDOW_HANDLES: {"value": ["win-1", "win-2"]},
            Command.GET_WINDOW_RECT: {"value": {"x": 10, "y": 20, "width": 1280, "height": 720}},
            Command.SET_WINDOW_RECT: {"value": {"x": 0, "y": 0, "width": 800, "height": 600}},
            Command.GET_TIMEOUTS: {"value": {"implicit": 0, "pageLoad": 300000, "script": 30000}},
            Command.GET_AVAILABLE_LOG_TYPES: {"value": ["browser", "driver"]},
            Command.GET_LOG: {"value": [{"level": "INFO", "message": "ok"}]},
            Command.GET_DOWNLOADABLE_FILES: {"value": {"names": ["report.pdf"]}},
            Command.DOWNLOAD_FILE: {
                "value": {"contents": _make_zip_b64("report.pdf", b"pdf-content")}
            },
            Command.GET_SCREEN_ORIENTATION: {"value": "PORTRAIT"},
            Command.ADD_VIRTUAL_AUTHENTICATOR: {"value": "auth-001"},
            Command.GET_CREDENTIALS: {"value": []},
        }
        return responses.get(command, {"value": None})

    executor.execute.side_effect = _execute
    return executor


def _make_zip_b64(filename: str, content: bytes) -> str:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(filename, content)
    return base64.b64encode(buf.getvalue()).decode("ascii")


@pytest.fixture
def driver(mock_executor):
    """Create a Remote WebDriver backed by the mocked RemoteConnection."""
    options = ChromeOptions()
    drv = WebDriver(command_executor=mock_executor, options=options)
    yield drv


# ---------------------------------------------------------------------------
# 1. BaseWebDriver, Session & Module Helpers
# ---------------------------------------------------------------------------

def test_base_webdriver_abc_and_isinstance(driver):
    assert isinstance(driver, BaseWebDriver)

    class CustomDriver:
        pass

    BaseWebDriver.register(CustomDriver)
    assert isinstance(CustomDriver(), BaseWebDriver)


def test_webdriver_init_requires_options():
    with pytest.raises(TypeError, match="options"):
        WebDriver(command_executor="http://127.0.0.1:4444", options=None)


def test_create_matches_single_and_multiple_options():
    caps = create_matches([ChromeOptions(), FirefoxOptions()])
    assert "capabilities" in caps
    assert "firstMatch" in caps["capabilities"]
    assert len(caps["capabilities"]["firstMatch"]) == 2
    assert caps["capabilities"]["firstMatch"][0]["browserName"] == "chrome"
    assert caps["capabilities"]["firstMatch"][1]["browserName"] == "firefox"


def test_get_remote_connection_returns_remote_connection():
    caps = ChromeOptions().to_capabilities()
    conn = get_remote_connection(caps, "http://127.0.0.1:4444", keep_alive=True, ignore_local_proxy=False)
    assert isinstance(conn, RemoteConnection)


def assert_executed(mock_executor, command, expected_params=None):
    """Verify command_executor.execute was called with command and expected params subset."""
    for call in mock_executor.execute.call_args_list:
        cmd, params = call.args[0], call.args[1] or {}
        if cmd == command:
            if expected_params is None or all(params.get(k) == v for k, v in expected_params.items()):
                return
    raise AssertionError(f"Expected command {command!r} with {expected_params!r} not found")


def test_session_properties_and_lifecycle(driver, mock_executor):
    assert driver.session_id == "session-123"
    assert driver.name == "chrome"
    assert driver.capabilities["browserVersion"] == "120.0"
    assert isinstance(driver.file_detector, LocalFileDetector)

    driver.close()
    assert_executed(mock_executor, Command.CLOSE)

    driver.quit()
    assert_executed(mock_executor, Command.QUIT)


# ---------------------------------------------------------------------------
# 2. Navigation & Page Properties
# ---------------------------------------------------------------------------

def test_navigation_methods(driver, mock_executor):
    driver.get("https://example.com")
    assert_executed(mock_executor, Command.GET, {"url": "https://example.com"})

    driver.back()
    assert_executed(mock_executor, Command.GO_BACK)

    driver.forward()
    assert_executed(mock_executor, Command.GO_FORWARD)

    driver.refresh()
    assert_executed(mock_executor, Command.REFRESH)

    assert driver.current_url == "https://example.com/dashboard"
    assert driver.title == "Example Title"
    assert "<html>" in driver.page_source


def test_navigation_history_back_and_forward_flow(driver, mock_executor):
    """Test Section 3.6: Navigation history and location (get, back, forward)."""
    history = []
    index = -1

    def stateful_execute(command, params=None):
        nonlocal index
        params = params or {}
        if command == Command.GET:
            del history[index + 1:]
            history.append(params["url"])
            index += 1
            return {"value": None}
        if command == Command.GO_BACK:
            if index > 0:
                index -= 1
            return {"value": None}
        if command == Command.GO_FORWARD:
            if index < len(history) - 1:
                index += 1
            return {"value": None}
        if command == Command.GET_CURRENT_URL:
            return {"value": history[index] if index >= 0 else "about:blank"}
        return {"value": None}

    mock_executor.execute.side_effect = stateful_execute

    driver.get("http://www.example.com")
    assert driver.current_url == "http://www.example.com"

    driver.get("http://www.example.com/about")
    assert driver.current_url == "http://www.example.com/about"

    driver.back()
    assert driver.current_url == "http://www.example.com"

    driver.forward()
    assert driver.current_url == "http://www.example.com/about"

    # Back then navigate to a new page truncates forward history
    driver.back()
    driver.get("http://www.example.com/contact")
    assert driver.current_url == "http://www.example.com/contact"
    driver.forward()
    assert driver.current_url == "http://www.example.com/contact"


def test_navigation_history_boundaries_and_driver_error(driver, mock_executor):
    """Test history boundaries and underlying driver-dependent errors on back/forward."""
    def error_execute(command, params=None):
        if command in (Command.GO_BACK, Command.GO_FORWARD):
            raise WebDriverException("Underlying browser driver failed to navigate history")
        return {"value": None}

    mock_executor.execute.side_effect = error_execute

    with pytest.raises(WebDriverException, match="Underlying browser driver"):
        driver.back()

    with pytest.raises(WebDriverException, match="Underlying browser driver"):
        driver.forward()


# ---------------------------------------------------------------------------
# 3. Element Finding, Creation & FileDetector Context
# ---------------------------------------------------------------------------

def test_find_element_and_find_elements(driver):
    el = driver.find_element(By.ID, "foo")
    assert isinstance(el, WebElement)
    assert el.id == "elem-1"

    els = driver.find_elements(By.CLASS_NAME, "foo")
    assert len(els) == 2
    assert all(isinstance(item, WebElement) for item in els)


def test_create_web_element(driver):
    el = driver.create_web_element("custom-id-99")
    assert isinstance(el, WebElement)
    assert el.id == "custom-id-99"


def test_file_detector_context_restores_original(driver):
    original = driver.file_detector
    with driver.file_detector_context(UselessFileDetector):
        assert isinstance(driver.file_detector, UselessFileDetector)
    assert driver.file_detector is original


# ---------------------------------------------------------------------------
# 4. Cookies
# ---------------------------------------------------------------------------

def test_cookie_operations(driver, mock_executor):
    driver.add_cookie({"name": "foo", "value": "bar", "path": "/", "secure": True})
    assert_executed(
        mock_executor,
        Command.ADD_COOKIE,
        {"cookie": {"name": "foo", "value": "bar", "path": "/", "secure": True}},
    )

    assert driver.get_cookie("foo") == {"name": "foo", "value": "bar"}
    assert driver.get_cookies() == [{"name": "foo", "value": "bar"}]

    driver.delete_cookie("foo")
    assert_executed(mock_executor, Command.DELETE_COOKIE, {"name": "foo"})

    driver.delete_all_cookies()
    assert_executed(mock_executor, Command.DELETE_ALL_COOKIES)


# ---------------------------------------------------------------------------
# 5. JavaScript Execution & Script Pinning
# ---------------------------------------------------------------------------

def test_execute_and_script_methods(driver, mock_executor):
    result = driver.execute_script("return document.title;")
    assert result == "Example Title"

    async_result = driver.execute_async_script(
        "var cb = arguments[arguments.length - 1]; cb('timeout');"
    )
    assert async_result == "timeout"

    key = driver.pin_script("return 42;")
    assert key in driver.get_pinned_scripts()
    driver.unpin(key)
    assert key not in driver.get_pinned_scripts()

    raw = driver.execute(Command.GET_TITLE)
    assert raw == {"value": "Example Title"}


# ---------------------------------------------------------------------------
# 6. Window Management, Screenshots & Print Page
# ---------------------------------------------------------------------------

def test_window_management(driver, mock_executor):
    assert driver.current_window_handle == "win-1"
    assert driver.window_handles == ["win-1", "win-2"]

    driver.maximize_window()
    assert_executed(mock_executor, Command.W3C_MAXIMIZE_WINDOW)

    driver.minimize_window()
    assert_executed(mock_executor, Command.MINIMIZE_WINDOW)

    driver.fullscreen_window()
    assert_executed(mock_executor, Command.FULLSCREEN_WINDOW)

    assert driver.get_window_position() == {"x": 10, "y": 20}
    assert driver.get_window_size() == {"width": 1280, "height": 720}
    assert driver.get_window_rect() == {"x": 10, "y": 20, "width": 1280, "height": 720}

    driver.set_window_position(0, 0)
    driver.set_window_size(800, 600)
    rect = driver.set_window_rect(x=0, y=0, width=800, height=600)
    assert rect == {"x": 0, "y": 0, "width": 800, "height": 600}


def test_screenshots_and_print_page(driver, tmp_path):
    assert driver.get_screenshot_as_png() == b"fake-png-bytes"
    assert driver.get_screenshot_as_base64() == base64.b64encode(b"fake-png-bytes").decode("ascii")

    png_file = tmp_path / "shot.png"
    assert driver.get_screenshot_as_file(str(png_file)) is True
    assert png_file.read_bytes() == b"fake-png-bytes"

    png_file2 = tmp_path / "shot2.png"
    assert driver.save_screenshot(str(png_file2)) is True
    assert png_file2.read_bytes() == b"fake-png-bytes"

    pdf_b64 = driver.print_page(PrintOptions())
    assert pdf_b64 == "JVBERi0xLjQK"


# ---------------------------------------------------------------------------
# 7. Timeouts
# ---------------------------------------------------------------------------

def test_timeouts(driver, mock_executor):
    driver.implicitly_wait(30)
    driver.set_page_load_timeout(30)
    driver.set_script_timeout(30)

    assert_executed(mock_executor, Command.SET_TIMEOUTS, {"implicit": 30000})
    assert_executed(mock_executor, Command.SET_TIMEOUTS, {"pageLoad": 30000})
    assert_executed(mock_executor, Command.SET_TIMEOUTS, {"script": 30000})

    timeouts = driver.timeouts
    assert timeouts.implicit_wait == 0


# ---------------------------------------------------------------------------
# 8. SwitchTo, Downloads & Mobile
# ---------------------------------------------------------------------------

def test_switch_to_downloads_and_mobile(driver, mock_executor, tmp_path):
    assert isinstance(driver.switch_to, SwitchTo)

    with pytest.raises(WebDriverException, match="enable downloads"):
        driver.get_downloadable_files()

    driver.capabilities["se:downloadsEnabled"] = True
    files = driver.get_downloadable_files()
    assert files == ["report.pdf"]

    driver.download_file("report.pdf", str(tmp_path))
    assert (tmp_path / "report.pdf").read_bytes() == b"pdf-content"

    driver.delete_downloadable_files()
    assert_executed(mock_executor, Command.DELETE_DOWNLOADABLE_FILES)

    assert driver.orientation == "PORTRAIT"
    assert driver.mobile is not None


# ---------------------------------------------------------------------------
# 9. Virtual Authenticator & Credentials
# ---------------------------------------------------------------------------

def test_virtual_authenticator_lifecycle(driver, mock_executor):
    auth_opts = VirtualAuthenticatorOptions()
    driver.add_virtual_authenticator(auth_opts)
    assert driver.virtual_authenticator_id == "auth-001"

    driver.set_user_verified(True)
    assert_executed(
        mock_executor,
        Command.SET_USER_VERIFIED,
        {"isUserVerified": True, "authenticatorId": "auth-001"},
    )

    assert driver.get_credentials() == []
    driver.remove_credential("cred-1")
    driver.remove_all_credentials()
    driver.remove_virtual_authenticator()
    assert_executed(
        mock_executor,
        Command.REMOVE_VIRTUAL_AUTHENTICATOR,
        {"authenticatorId": "auth-001"},
    )
