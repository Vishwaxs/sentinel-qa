"""Cart page object for the SauceDemo web application."""

from __future__ import annotations

from src.pages.base_page import BasePage


class CartPage(BasePage):
    path = "/cart.html"

    ITEM = ".cart_item"
    ITEM_NAME = ".inventory_item_name"
    CHECKOUT = "[data-test='checkout']"
    CONTINUE_SHOPPING = "[data-test='continue-shopping']"

    def is_loaded(self) -> bool:
        return self.is_visible(self.CHECKOUT)

    def item_count(self) -> int:
        return self.count(self.ITEM)

    def item_names(self) -> list[str]:
        names = self.page.locator(self.ITEM_NAME)
        return [names.nth(i).inner_text().strip() for i in range(names.count())]

    def contains(self, product_name: str) -> bool:
        return product_name in self.item_names()
