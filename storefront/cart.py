from __future__ import annotations

from decimal import Decimal

from .discounts import Discount
from .inventory import Inventory, OutOfStockError
from .models import CartItem, Order, money


class Cart:
    def __init__(self, inventory: Inventory, tax_rate: float = 0.08):
        self.inventory = inventory
        self.tax_rate = Decimal(str(tax_rate))
        self._items: dict[str, CartItem] = {}
        self._discount: Discount | None = None

    def add(self, sku: str, quantity: int = 1) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        product = self.inventory.get(sku)
        current = self._items[sku].quantity if sku in self._items else 0
        if current + quantity > self.inventory.stock(sku):
            raise OutOfStockError(f"only {self.inventory.stock(sku)} of {sku} in stock")
        self._items[sku] = CartItem(product, current + quantity)

    def remove(self, sku: str, quantity: int | None = None) -> None:
        if sku not in self._items:
            return
        if quantity is None or quantity >= self._items[sku].quantity:
            del self._items[sku]
        else:
            self._items[sku].quantity -= quantity

    def apply(self, discount: Discount) -> None:
        self._discount = discount

    @property
    def items(self) -> list[CartItem]:
        return list(self._items.values())

    @property
    def subtotal(self) -> Decimal:
        return money(sum((i.subtotal for i in self.items), Decimal(0)))

    @property
    def discount(self) -> Decimal:
        return self._discount.amount(self.items) if self._discount else money(0)

    @property
    def tax(self) -> Decimal:
        return money((self.subtotal - self.discount) * self.tax_rate)

    @property
    def total(self) -> Decimal:
        return money(self.subtotal - self.discount + self.tax)

    def checkout(self) -> Order:
        if not self._items:
            raise ValueError("cart is empty")
        for item in self.items:
            self.inventory.reserve(item.product.sku, item.quantity)
        order = Order(self.items, self.subtotal, self.discount, self.tax, self.total)
        self._items.clear()
        self._discount = None
        return order
