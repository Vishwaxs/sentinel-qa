"""Pytest fixtures and hooks — the backbone of the framework.

Responsibilities centralised here so test files stay declarative:
* one Playwright instance + browser per session (fast),
* a fresh, isolated browser context + page per test (no state bleed),
* automatic **screenshot + Playwright trace capture on failure**, attached to the report,
* ready-to-use page objects (``login_page``, ``inventory_page``) and an ``api_client``.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright

from src.api import ApiClient
from src.config import Settings, get_settings
from src.core import BrowserFactory
from src.core.logger import get_logger
from src.pages import InventoryPage, LoginPage

try:  # Allure is optional; the suite still runs without it.
    import allure
except ImportError:  # pragma: no cover
    allure = None  # type: ignore[assignment]

log = get_logger("conftest")


def _reports_subdir(*parts: str) -> Path:
    path = Path(get_settings().reports_dir).joinpath(*parts)
    path.mkdir(parents=True, exist_ok=True)
    return path


def _test_failed(node: pytest.Item) -> bool:
    report = getattr(node, "rep_call", None)
    return bool(report and report.failed)


# --------------------------------------------------------------------------- #
# Session-scoped infrastructure
# --------------------------------------------------------------------------- #
@pytest.fixture(scope="session")
def settings() -> Settings:
    return get_settings()


@pytest.fixture(scope="session")
def _playwright() -> Iterator[object]:
    with sync_playwright() as pw:
        yield pw


@pytest.fixture(scope="session")
def browser_factory(_playwright: object, settings: Settings) -> BrowserFactory:
    return BrowserFactory(_playwright, settings)  # type: ignore[arg-type]


@pytest.fixture(scope="session")
def browser(browser_factory: BrowserFactory) -> Iterator[Browser]:
    instance = browser_factory.launch()
    yield instance
    instance.close()


# --------------------------------------------------------------------------- #
# Function-scoped, isolated per test
# --------------------------------------------------------------------------- #
@pytest.fixture
def context(
    browser_factory: BrowserFactory,
    browser: Browser,
    settings: Settings,
    request: pytest.FixtureRequest,
) -> Iterator[BrowserContext]:
    ctx = browser_factory.new_context(browser)
    yield ctx

    if settings.capture_trace:
        if _test_failed(request.node):
            trace_path = _reports_subdir("traces") / f"{request.node.name}.zip"
            ctx.tracing.stop(path=str(trace_path))
            log.info("Trace saved: %s", trace_path)
        else:
            ctx.tracing.stop()
    ctx.close()


@pytest.fixture
def page(
    context: BrowserContext,
    settings: Settings,
    request: pytest.FixtureRequest,
) -> Iterator[Page]:
    pg = context.new_page()
    pg.set_default_timeout(settings.default_timeout_ms)
    yield pg

    if _test_failed(request.node):
        try:
            shot = pg.screenshot(full_page=True)
            (_reports_subdir("screenshots") / f"{request.node.name}.png").write_bytes(shot)
            if allure is not None:
                allure.attach(
                    shot,
                    name=f"screenshot_{request.node.name}",
                    attachment_type=allure.attachment_type.PNG,
                )
            log.info("Screenshot captured for failed test: %s", request.node.name)
        except Exception as exc:  # noqa: BLE001 — never mask the real test failure
            log.warning("Could not capture screenshot: %s", exc)
    pg.close()


# --------------------------------------------------------------------------- #
# Convenience page objects / clients
# --------------------------------------------------------------------------- #
@pytest.fixture
def login_page(page: Page) -> LoginPage:
    return LoginPage(page).open()  # type: ignore[return-value]


@pytest.fixture
def inventory_page(page: Page, settings: Settings) -> InventoryPage:
    """A logged-in inventory page — composes the login flow with standard creds."""
    LoginPage(page).open().login(settings.standard_user, settings.standard_password)
    inventory = InventoryPage(page)
    assert inventory.is_loaded(), "Inventory page did not load after standard login"
    return inventory


@pytest.fixture
def api_client(settings: Settings) -> Iterator[ApiClient]:
    with ApiClient(settings) as client:
        yield client


# --------------------------------------------------------------------------- #
# Hooks
# --------------------------------------------------------------------------- #
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Expose each phase's report on the item so fixtures can detect failure."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)
