"""Storefront: a lightweight e-commerce backend (catalog, cart, discounts, orders)."""

from .models import Product, CartItem, Order
from .inventory import Inventory, OutOfStockError
from .cart import Cart
from .discounts import Discount, PercentOff, FixedOff, BuyXGetY

__all__ = [
    "Product", "CartItem", "Order", "Inventory", "OutOfStockError",
    "Cart", "Discount", "PercentOff", "FixedOff", "BuyXGetY",
]
__version__ = "0.1.0"
