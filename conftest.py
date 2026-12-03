"""Browser fixtures and viewport-only per-test screenshots."""

from datetime import datetime
from pathlib import Path
import os
import re

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

import data
import helpers


PROJECT_ROOT = Path(__file__).resolve().parent
SCREENSHOTS_DIR = PROJECT_ROOT / "artifacts" / "screenshots"
SKIP_REASON_PATH = PROJECT_ROOT / "artifacts" / "reports" / "skip-reason.txt"

_SKIP_UNSET = (
    "SERVER_URL is not set. Add a repository variable or secret named SERVER_URL, "
    "or set URBAN_ROUTES_URL in .env. Skipped so CI does not pass without a server."
)


def _enabled(name):
    return os.getenv(name, "").strip().lower() in {"1", "true", "yes"}


def server_skip_reason():
    """Return a skip message when the suite must not run, else None."""
    url = data.URBAN_ROUTES_URL
    if not url:
        return _SKIP_UNSET
    if not helpers.is_url_reachable(url):
        return (
            f"Urban Routes server is unreachable (no HTTP 200): {url}. "
            "Skipped so CI does not pass against a dead server. "
            "Update SERVER_URL or URBAN_ROUTES_URL."
        )
    return None


def pytest_collection_modifyitems(config, items):
    reason = server_skip_reason()
    config._urban_routes_skip_reason = reason
    if not reason:
        return
    skip = pytest.mark.skip(reason=reason)
    for item in items:
        item.add_marker(skip)


def pytest_sessionfinish(session, exitstatus):
    """In CI, skipping the whole suite is a failed job, not a green pass."""
    reason = getattr(session.config, "_urban_routes_skip_reason", None)
    if not reason or not _enabled("CI"):
        return
    if exitstatus not in (0, pytest.ExitCode.OK):
        return
    SKIP_REASON_PATH.parent.mkdir(parents=True, exist_ok=True)
    SKIP_REASON_PATH.write_text(reason + "\n", encoding="utf-8")
    print(f"\n[ci] Not passing: {reason}")
    session.exitstatus = pytest.ExitCode.TESTS_FAILED


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    setattr(item, f"rep_{outcome.get_result().when}", outcome.get_result())


def _chrome_options():
    options = Options()
    options.set_capability("goog:loggingPrefs", {"performance": "ALL"})
    if _enabled("HEADLESS") or _enabled("CI"):
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
    if _enabled("CI"):
        # GitHub-hosted runners need these flags or Chrome does not start.
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
    return options


@pytest.fixture
def driver(request):
    """Start Chrome and save the final browser viewport for each test."""
    browser = webdriver.Chrome(options=_chrome_options())
    browser.implicitly_wait(0)

    try:
        yield browser
    finally:
        try:
            _save_screenshot(browser, _artifact_name(request.node.nodeid), request.node)
        finally:
            browser.quit()


def _artifact_name(test_id):
    safe_test_id = re.sub(r"[^A-Za-z0-9_.-]+", "_", test_id).strip("._")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    return f"{safe_test_id}_{timestamp}"


def _save_screenshot(browser, artifact_name, test_node):
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    screenshot_path = SCREENSHOTS_DIR / f"{artifact_name}.png"
    try:
        screenshot_path.write_bytes(browser.get_screenshot_as_png())
        result = getattr(test_node, "rep_call", None)
        status = "passed" if result and result.passed else "failed"
        print(f"\n[artifacts] Screenshot ({status}): {screenshot_path.relative_to(PROJECT_ROOT)}")
    except Exception as error:
        print(f"\n[artifacts] Could not save browser screenshot: {error}")
