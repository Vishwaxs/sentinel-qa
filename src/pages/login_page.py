"""Login page object for the SauceDemo web application."""

from __future__ import annotations

from src.pages.base_page import BasePage


class LoginPage(BasePage):
    path = "/"

    # Locators (kept together so a UI change is a one-line edit)
    USERNAME = "#user-name"
    PASSWORD = "#password"
    LOGIN_BUTTON = "#login-button"
    ERROR_BANNER = "[data-test='error']"

    def login(self, username: str, password: str) -> None:
        """Fill credentials and submit the login form."""
        self.log.info("Logging in as %r", username)
        self.fill(self.USERNAME, username)
        self.fill(self.PASSWORD, password)
        self.click(self.LOGIN_BUTTON)

    def error_message(self) -> str:
        """Return the validation/error banner text (empty string if none)."""
        if self.is_visible(self.ERROR_BANNER, timeout=4_000):
            return self.text(self.ERROR_BANNER)
        return ""

    def is_loaded(self) -> bool:
        return self.is_visible(self.LOGIN_BUTTON)
