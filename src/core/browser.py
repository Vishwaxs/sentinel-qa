"""Browser lifecycle factory.

Wraps Playwright's launch/context creation so tests never talk to the raw Playwright
API directly. Centralising this keeps cross-browser support (chromium/firefox/webkit),
viewport, headless mode, and tracing configuration in exactly one place.
"""

from __future__ import annotations

from pathlib import Path

from playwright.sync_api import Browser, BrowserContext, Playwright

from src.config import Settings
from src.core.logger import get_logger

log = get_logger("core.browser")


class BrowserFactory:
    """Create Playwright browsers and contexts from :class:`Settings`."""

    def __init__(self, playwright: Playwright, settings: Settings) -> None:
        self._playwright = playwright
        self._settings = settings

    def launch(self) -> Browser:
        engine = getattr(self._playwright, self._settings.browser)
        log.info(
            "Launching %s (headless=%s, slow_mo=%dms)",
            self._settings.browser,
            self._settings.headless,
            self._settings.slow_mo_ms,
        )
        return engine.launch(
            headless=self._settings.headless,
            slow_mo=self._settings.slow_mo_ms,
        )

    def new_context(self, browser: Browser) -> BrowserContext:
        record_dir: str | None = None
        if self._settings.capture_video:
            record_dir = str(Path(self._settings.reports_dir) / "videos")
            Path(record_dir).mkdir(parents=True, exist_ok=True)

        context = browser.new_context(
            viewport=self._settings.viewport,
            record_video_dir=record_dir,
            base_url=self._settings.ui_base_url,
            ignore_https_errors=True,
        )
        context.set_default_timeout(self._settings.default_timeout_ms)

        if self._settings.capture_trace:
            context.tracing.start(screenshots=True, snapshots=True, sources=True)

        return context
