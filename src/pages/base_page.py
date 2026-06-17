"""Base page object.

Every page object inherits from :class:`BasePage`, which wraps the Playwright ``Page``
with auto-waiting, logging, and a small, intention-revealing vocabulary (``click``,
``fill``, ``text``...). Tests therefore never touch raw Playwright selectors or sprinkle
``sleep`` calls — locators and waits live behind the page API.
"""

from __future__ import annotations

import re

from playwright.sync_api import Locator, Page, expect

from src.core.logger import get_logger


class BasePage:
    """Common interactions shared by all concrete page objects."""

    #: Concrete pages override this with their canonical path (e.g. ``/inventory.html``).
    path: str = "/"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.log = get_logger(f"page.{type(self).__name__}")

    # --- navigation ---------------------------------------------------------
    def open(self) -> BasePage:
        self.log.info("Navigating to %s", self.path)
        self.page.goto(self.path, wait_until="domcontentloaded")
        return self

    @property
    def current_url(self) -> str:
        return self.page.url

    # --- interactions (all auto-wait via Playwright) ------------------------
    def click(self, selector: str) -> None:
        self.log.debug("click %s", selector)
        self.page.locator(selector).click()

    def fill(self, selector: str, value: str) -> None:
        self.log.debug("fill %s", selector)
        field = self.page.locator(selector)
        field.clear()
        field.fill(value)

    def text(self, selector: str) -> str:
        return (self.page.locator(selector).inner_text()).strip()

    def is_visible(self, selector: str, timeout: float | None = None) -> bool:
        try:
            self.page.locator(selector).wait_for(state="visible", timeout=timeout)
            return True
        except Exception:  # noqa: BLE001 — visibility check must never raise
            return False

    def count(self, selector: str) -> int:
        return self.page.locator(selector).count()

    def locator(self, selector: str) -> Locator:
        return self.page.locator(selector)

    # --- assertions (web-first, retrying) -----------------------------------
    def expect_visible(self, selector: str) -> None:
        expect(self.page.locator(selector)).to_be_visible()

    def expect_url_contains(self, fragment: str) -> None:
        expect(self.page).to_have_url(re.compile(re.escape(fragment)))
