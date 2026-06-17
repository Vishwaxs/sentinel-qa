"""UI authentication tests — happy path (smoke) + data-driven scenarios (regression)."""

from __future__ import annotations

import allure
import pytest

from src.pages import InventoryPage
from src.utils import load_csv_rows

LOGIN_CASES = load_csv_rows("login_cases.csv")


@allure.feature("Authentication")
@pytest.mark.ui
class TestLogin:
    @allure.story("A valid user reaches the inventory page")
    @pytest.mark.smoke
    def test_standard_user_can_login(self, login_page, settings):
        login_page.login(settings.standard_user, settings.standard_password)

        inventory = InventoryPage(login_page.page)
        assert inventory.is_loaded(), "Inventory page did not load after a valid login"
        inventory.expect_url_contains("inventory.html")

    @allure.story("Login outcomes are correct across many credential combinations")
    @pytest.mark.regression
    @pytest.mark.parametrize(
        "case",
        LOGIN_CASES,
        ids=[case["case_id"] for case in LOGIN_CASES],
    )
    def test_login_scenarios(self, login_page, case):
        login_page.login(case["username"], case["password"])
        should_login = case["should_login"].strip().lower() == "true"

        if should_login:
            inventory = InventoryPage(login_page.page)
            assert inventory.is_loaded(), "Expected a successful login but inventory not shown"
        else:
            assert login_page.error_message() == case["expected_error"]
