"""API tests for the products domain — status, schema contract, and query params."""

from __future__ import annotations

import allure
import pytest

from src.api import Product


@allure.feature("Products API")
@pytest.mark.api
class TestProductsApi:
    @allure.story("Listing products returns a valid, schema-conformant collection")
    @pytest.mark.smoke
    def test_list_products_returns_valid_schema(self, api_client):
        response = api_client.get("/products")
        api_client.expect_status(response, 200)

        payload = response.json()
        assert isinstance(payload, list) and payload, "expected a non-empty product list"

        products = [Product.model_validate(item) for item in payload]  # contract check
        assert all(product.price >= 0 for product in products)

    @allure.story("A single product can be fetched by id")
    @pytest.mark.regression
    def test_get_single_product(self, api_client):
        response = api_client.get("/products/1")
        api_client.expect_status(response, 200)

        product = Product.model_validate(response.json())
        assert product.id == 1
        assert product.title

    @allure.story("The limit query parameter bounds the result set")
    @pytest.mark.regression
    def test_limit_query_param(self, api_client):
        response = api_client.get("/products", params={"limit": 3})
        api_client.expect_status(response, 200)
        assert len(response.json()) == 3

    @allure.story("Categories endpoint returns the catalogue taxonomy")
    @pytest.mark.regression
    def test_categories_endpoint(self, api_client):
        response = api_client.get("/products/categories")
        api_client.expect_status(response, 200)

        categories = response.json()
        assert isinstance(categories, list) and categories
