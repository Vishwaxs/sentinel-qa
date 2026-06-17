"""Inventory (products) page object for the SauceDemo web application."""

from __future__ import annotations

import re

from src.pages.base_page import BasePage
from src.pages.cart_page import CartPage


class InventoryPage(BasePage):
    path = "/inventory.html"

    TITLE = ".title"
    ITEM = ".inventory_item"
    CART_BADGE = ".shopping_cart_badge"
    CART_LINK = ".shopping_cart_link"

    def _slug(self, product_name: str) -> str:
        return re.sub(r"[^a-z0-9]+", "-", product_name.strip().lower()).strip("-")

    def is_loaded(self) -> bool:
        return self.is_visible(self.TITLE) and self.text(self.TITLE) == "Products"

    def product_count(self) -> int:
        return self.count(self.ITEM)

    def add_to_cart(self, product_name: str) -> None:
        self.log.info("Adding %r to cart", product_name)
        self.click(f"[data-test='add-to-cart-{self._slug(product_name)}']")

    def cart_count(self) -> int:
        if not self.is_visible(self.CART_BADGE, timeout=2_000):
            return 0
        return int(self.text(self.CART_BADGE))

    def open_cart(self) -> CartPage:
        self.click(self.CART_LINK)
        return CartPage(self.page)
