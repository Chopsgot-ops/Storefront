from __future__ import annotations

import json
from pathlib import Path

from .models import Product


class OutOfStockError(Exception):
    pass


class Inventory:
    """Tracks products and stock levels."""

    def __init__(self):
        self._products: dict[str, Product] = {}
        self._stock: dict[str, int] = {}

    def add_product(self, product: Product, quantity: int = 0) -> None:
        if quantity < 0:
            raise ValueError("quantity cannot be negative")
        self._products[product.sku] = product
        self._stock[product.sku] = self._stock.get(product.sku, 0) + quantity

    def get(self, sku: str) -> Product:
        try:
            return self._products[sku]
        except KeyError:
            raise KeyError(f"unknown SKU: {sku}") from None

    def stock(self, sku: str) -> int:
        self.get(sku)
        return self._stock[sku]

    def reserve(self, sku: str, quantity: int) -> None:
        if self.stock(sku) < quantity:
            raise OutOfStockError(f"{sku}: requested {quantity}, available {self._stock[sku]}")
        self._stock[sku] -= quantity

    def restock(self, sku: str, quantity: int) -> None:
        self.get(sku)
        self._stock[sku] += quantity

    def low_stock(self, threshold: int = 5) -> list[Product]:
        return [self._products[s] for s, q in self._stock.items() if q <= threshold]

    def products(self) -> list[Product]:
        return list(self._products.values())

    @classmethod
    def from_json(cls, path: str | Path) -> "Inventory":
        inv = cls()
        for row in json.loads(Path(path).read_text(encoding="utf-8")):
            inv.add_product(
                Product(row["sku"], row["name"], row["price"], row.get("category", "general")),
                row.get("stock", 0),
            )
        return inv
