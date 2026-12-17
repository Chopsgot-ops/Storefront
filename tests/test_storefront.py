from decimal import Decimal

import pytest

from storefront import BuyXGetY, Cart, FixedOff, Inventory, OutOfStockError, PercentOff, Product


@pytest.fixture
def inv():
    i = Inventory()
    i.add_product(Product("A", "Apple", 2.50), 10)
    i.add_product(Product("B", "Bread", 4.00), 3)
    return i


def test_subtotal_and_tax(inv):
    cart = Cart(inv, tax_rate=0.10)
    cart.add("A", 4)
    cart.add("B")
    assert cart.subtotal == Decimal("14.00")
    assert cart.tax == Decimal("1.40")
    assert cart.total == Decimal("15.40")


def test_cannot_exceed_stock(inv):
    cart = Cart(inv)
    with pytest.raises(OutOfStockError):
        cart.add("B", 4)


def test_percent_discount(inv):
    cart = Cart(inv, tax_rate=0)
    cart.add("A", 4)
    cart.apply(PercentOff("TEN", 10))
    assert cart.total == Decimal("9.00")


def test_fixed_discount_minimum(inv):
    cart = Cart(inv, tax_rate=0)
    cart.add("A", 1)
    cart.apply(FixedOff("FIVE", 5, min_subtotal=10))
    assert cart.discount == Decimal("0.00")
    cart.add("A", 3)
    assert cart.discount == Decimal("5.00")


def test_buy_x_get_y(inv):
    cart = Cart(inv, tax_rate=0)
    cart.add("A", 6)
    cart.apply(BuyXGetY("B2G1", "A", buy=2, free=1))
    assert cart.discount == Decimal("5.00")


def test_checkout_reserves_stock(inv):
    cart = Cart(inv)
    cart.add("B", 2)
    order = cart.checkout()
    assert inv.stock("B") == 1
    assert cart.items == []
    assert order.to_dict()["items"][0]["quantity"] == 2


def test_empty_checkout(inv):
    with pytest.raises(ValueError):
        Cart(inv).checkout()


def test_low_stock(inv):
    assert [p.sku for p in inv.low_stock(3)] == ["B"]
