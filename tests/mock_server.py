"""Lightweight FakeStore-compatible HTTP server for deterministic CI runs.

Used when external CI runners are blocked by upstream anti-bot/Cloudflare rules on
``fakestoreapi.com``. Implements the subset of FakeStore endpoints exercised by
``tests/api`` and ``tests/perf/locustfile.py``.
"""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PRODUCTS = [
    {
        "id": 1,
        "title": "Fjallraven - Foldsack No. 1 Backpack",
        "price": 109.95,
        "description": "Everyday pack with padded laptop sleeve.",
        "category": "men's clothing",
        "image": "https://fakestoreapi.com/img/81fPKd-2AYL._AC_SL1500_.jpg",
        "rating": {"rate": 3.9, "count": 120},
    },
    {
        "id": 2,
        "title": "Mens Casual Premium Slim Fit T-Shirts",
        "price": 22.3,
        "description": "Slim-fitting breathable cotton raglan shirt.",
        "category": "men's clothing",
        "image": "https://fakestoreapi.com/img/71-3HjGNDUL._AC_SY879._SX._UX._SY._UY_.jpg",
        "rating": {"rate": 4.1, "count": 259},
    },
    {
        "id": 3,
        "title": "Mens Cotton Jacket",
        "price": 55.99,
        "description": "All-season outdoor cotton utility jacket.",
        "category": "men's clothing",
        "image": "https://fakestoreapi.com/img/71li-ujtlUL._AC_UX679_.jpg",
        "rating": {"rate": 4.7, "count": 500},
    },
    {
        "id": 4,
        "title": "Solid Gold Petite Micropave",
        "price": 168.0,
        "description": "Satisfaction guaranteed micropave ring.",
        "category": "jewelery",
        "image": "https://fakestoreapi.com/img/61sbMiUnoGL._AC_UL640_QL65_ML3_.jpg",
        "rating": {"rate": 3.9, "count": 70},
    },
]

CATEGORIES = ["electronics", "jewelery", "men's clothing", "women's clothing"]


class FakeStoreHandler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: object) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return

    def do_GET(self) -> None:  # noqa: N802 — BaseHTTPRequestHandler dispatch name
        parsed = urlparse(self.path)
        if parsed.path == "/products":
            qs = parse_qs(parsed.query)
            limit_raw = qs.get("limit", [None])[0]
            items = PRODUCTS[: int(limit_raw)] if limit_raw else PRODUCTS
            self._send_json(200, items)
        elif parsed.path == "/products/categories":
            self._send_json(200, CATEGORIES)
        elif parsed.path.startswith("/products/"):
            raw_id = parsed.path.removeprefix("/products/")
            match = next((p for p in PRODUCTS if str(p["id"]) == raw_id), None)
            self._send_json(200 if match else 404, match or {"error": "not found"})
        else:
            self._send_json(404, {"error": "not found"})

    def do_POST(self) -> None:  # noqa: N802 — BaseHTTPRequestHandler dispatch name
        if self.path != "/auth/login":
            self._send_json(404, {"error": "not found"})
            return
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length) or b"{}")
        expected_user = os.getenv("API_USER", "mor_2314")
        expected_pass = os.getenv("API_PASSWORD", "83r5^_")
        if body.get("username") == expected_user and body.get("password") == expected_pass:
            self._send_json(200, {"token": "ci_demo_jwt_token_sentinel_qa"})
        else:
            self._send_json(401, {"error": "username or password is incorrect"})


def main() -> None:
    port = int(os.getenv("MOCK_PORT", "8765"))
    server = ThreadingHTTPServer(("127.0.0.1", port), FakeStoreHandler)
    server.serve_forever()


if __name__ == "__main__":
    main()
