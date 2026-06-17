"""Centralised, environment-driven configuration.

All runtime knobs (target URLs, credentials, browser, timeouts) are read from the
environment (or a local ``.env`` file) so the exact same test code runs unchanged on a
developer laptop, in Docker, and in CI. Nothing here is hard-coded against a single
environment, and no real secret is ever committed — see ``.env.example``.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BrowserName = Literal["chromium", "firefox", "webkit"]


class Settings(BaseSettings):
    """Strongly-typed framework settings, validated at load time."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # --- Targets under test -------------------------------------------------
    ui_base_url: str = Field(
        default="https://www.saucedemo.com",
        description="Base URL of the web application under test.",
    )
    api_base_url: str = Field(
        default="https://fakestoreapi.com",
        description="Base URL of the REST API under test.",
    )

    # --- UI credentials (demo app — public, non-secret) ---------------------
    standard_user: str = Field(default="standard_user")
    standard_password: str = Field(default="secret_sauce")

    # --- API credentials (FakeStore public demo creds) ----------------------
    api_user: str = Field(default="mor_2314")
    api_password: str = Field(default="83r5^_")

    # --- Browser / runtime --------------------------------------------------
    browser: BrowserName = Field(default="chromium")
    headless: bool = Field(default=True)
    slow_mo_ms: int = Field(default=0, ge=0)
    viewport_width: int = Field(default=1366, ge=320)
    viewport_height: int = Field(default=900, ge=240)

    # --- Timeouts (milliseconds / seconds) ----------------------------------
    default_timeout_ms: int = Field(default=15_000, ge=1_000)
    api_timeout_s: float = Field(default=20.0, gt=0)
    api_max_retries: int = Field(default=3, ge=0)

    # --- Artefacts ----------------------------------------------------------
    capture_trace: bool = Field(default=True, description="Save a Playwright trace on failure.")
    capture_video: bool = Field(default=False)
    reports_dir: str = Field(default="reports")

    @property
    def viewport(self) -> dict[str, int]:
        return {"width": self.viewport_width, "height": self.viewport_height}


@lru_cache
def get_settings() -> Settings:
    """Return a cached singleton of :class:`Settings`."""
    return Settings()
