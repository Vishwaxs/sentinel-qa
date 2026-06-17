"""API authentication tests — positive token issuance + negative rejection."""

from __future__ import annotations

import allure
import pytest

from src.api import AuthResponse


@allure.feature("Authentication API")
@pytest.mark.api
class TestAuthApi:
    @allure.story("Valid credentials are exchanged for a session token")
    @pytest.mark.smoke
    def test_login_returns_token(self, api_client, settings):
        response = api_client.post(
            "/auth/login",
            json={"username": settings.api_user, "password": settings.api_password},
        )
        # A successful auth may return 200 OK or 201 Created depending on the service.
        assert response.status_code in (200, 201), (
            f"expected a success status, got {response.status_code}: {response.text[:200]}"
        )

        auth = AuthResponse.model_validate(response.json())
        assert auth.token

    @allure.story("Bogus credentials never yield a valid token")
    @pytest.mark.regression
    def test_login_with_invalid_credentials_is_rejected(self, api_client):
        response = api_client.post(
            "/auth/login",
            json={"username": "definitely_not_a_user", "password": "wrong"},
        )

        if response.status_code == 200:
            body = response.json()
            assert not body.get("token"), "API issued a token for invalid credentials"
        else:
            assert response.status_code in (400, 401, 403)
