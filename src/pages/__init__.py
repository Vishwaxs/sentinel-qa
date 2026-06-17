"""Page Object Model — one class per screen of the application under test."""

from .base_page import BasePage
from .cart_page import CartPage
from .inventory_page import InventoryPage
from .login_page import LoginPage

__all__ = ["BasePage", "CartPage", "InventoryPage", "LoginPage"]
