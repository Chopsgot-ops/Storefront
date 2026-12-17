from __future__ import annotations

from abc import ABC, abstractmethod
from decimal import Decimal

from .models import CartItem, money


class Discount(ABC):
    code: str

    @abstractmethod
    def amount(self, items: list[CartItem]) -> Decimal:
        """Return the discount amount (non-negative) for these items."""


class PercentOff(Discount):
    def __init__(self, code: str, percent: float, min_subtotal: float = 0):
        if not 0 < percent <= 100:
            raise ValueError("percent must be in (0, 100]")
        self.code, self.percent, self.min_subtotal = code, Decimal(str(percent)), money(min_subtotal)

    def amount(self, items):
        subtotal = sum((i.subtotal for i in items), Decimal(0))
        if subtotal < self.min_subtotal:
            return money(0)
        return money(subtotal * self.percent / 100)


class FixedOff(Discount):
    def __init__(self, code: str, value: float, min_subtotal: float = 0):
        self.code, self.value, self.min_subtotal = code, money(value), money(min_subtotal)

    def amount(self, items):
        subtotal = sum((i.subtotal for i in items), Decimal(0))
        if subtotal < self.min_subtotal:
            return money(0)
        return min(self.value, money(subtotal))


class BuyXGetY(Discount):
    """Buy X of a SKU, get Y of the same SKU free."""

    def __init__(self, code: str, sku: str, buy: int, free: int):
        self.code, self.sku, self.buy, self.free = code, sku, buy, free

    def amount(self, items):
        for item in items:
            if item.product.sku == self.sku:
                groups = item.quantity // (self.buy + self.free)
                return money(groups * self.free * item.product.price)
        return money(0)
