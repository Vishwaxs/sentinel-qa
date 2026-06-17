"""UI shopping-cart tests — exercise the add-to-cart flow end to end."""

from __future__ import annotations

import allure
import pytest

PRODUCTS = ["Sauce Labs Backpack", "Sauce Labs Bike Light", "Sauce Labs Bolt T-Shirt"]


@allure.feature("Shopping Cart")
@pytest.mark.ui
class TestCart:
    @allure.story("Adding one item updates the cart badge")
    @pytest.mark.smoke
    def test_add_single_item_updates_badge(self, inventory_page):
        inventory_page.add_to_cart("Sauce Labs Backpack")
        assert inventory_page.cart_count() == 1

    @allure.story("All added items are present on the cart page")
    @pytest.mark.regression
    def test_added_items_appear_in_cart(self, inventory_page):
        for name in PRODUCTS:
            inventory_page.add_to_cart(name)
        assert inventory_page.cart_count() == len(PRODUCTS)

        cart = inventory_page.open_cart()
        assert cart.is_loaded(), "Cart page did not load"
        assert cart.item_count() == len(PRODUCTS)
        for name in PRODUCTS:
            assert cart.contains(name), f"{name!r} is missing from the cart"
