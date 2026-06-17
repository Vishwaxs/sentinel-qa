"""Performance smoke test (Locust).

Models a shopper browsing the catalogue. Run headless in CI as a *smoke* load check
(a handful of users for a few seconds) or interactively for exploratory load profiling::

    locust -f tests/perf/locustfile.py --headless -u 10 -r 2 -t 30s \
        -H https://fakestoreapi.com

It asserts nothing by itself; gate on Locust's exit code / failure ratio in CI.
"""

from __future__ import annotations

import os

from locust import HttpUser, between, task


class StorefrontUser(HttpUser):
    """A virtual user that browses products and categories."""

    host = os.getenv("API_BASE_URL", "https://fakestoreapi.com")
    wait_time = between(0.5, 2.0)

    @task(3)
    def browse_products(self) -> None:
        self.client.get("/products", name="GET /products")

    @task(2)
    def view_product(self) -> None:
        self.client.get("/products/1", name="GET /products/:id")

    @task(1)
    def list_categories(self) -> None:
        self.client.get("/products/categories", name="GET /products/categories")
