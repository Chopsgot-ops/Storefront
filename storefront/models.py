from __future__ import annotations

import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def money(value) -> Decimal:
    """Normalize any numeric value to a 2-decimal Decimal."""
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    price: Decimal
    category: str = "general"

    def __post_init__(self):
        object.__setattr__(self, "price", money(self.price))
        if self.price < 0:
            raise ValueError("price cannot be negative")


@dataclass
class CartItem:
    product: Product
    quantity: int

    @property
    def subtotal(self) -> Decimal:
        return money(self.product.price * self.quantity)


@dataclass
class Order:
    items: list[CartItem]
    subtotal: Decimal
    discount: Decimal
    tax: Decimal
    total: Decimal
    order_id: str = field(default_factory=lambda: uuid.uuid4().hex[:10].upper())
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> dict:
        return {
            "order_id": self.order_id,
            "created_at": self.created_at,
            "items": [
                {"sku": i.product.sku, "name": i.product.name,
                 "unit_price": str(i.product.price), "quantity": i.quantity}
                for i in self.items
            ],
            "subtotal": str(self.subtotal),
            "discount": str(self.discount),
            "tax": str(self.tax),
            "total": str(self.total),
        }
