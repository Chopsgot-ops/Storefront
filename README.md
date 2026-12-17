# Storefront

A lightweight e-commerce backend written in pure Python: product catalog, inventory tracking, shopping cart, promo codes, tax calculation and order checkout — with an interactive CLI.

## Features

- **Catalog & inventory** loaded from JSON, with stock reservation and low-stock reporting
- **Cart** with quantity validation against available stock
- **Discounts**: percentage off, fixed amount off (with minimum spend), buy-X-get-Y
- **Exact money math** using `Decimal` (no floating-point rounding errors)
- **Checkout** produces an order with ID and timestamp, saved as JSON
- Zero runtime dependencies

## Quick start

```bash
git clone <this-repo-url>
cd storefront
python -m storefront
```

Example session:

```
> list
> add TSHIRT-01 2
> add MUG-01 3
> promo MUG3FOR2
> checkout
  order 4455530CFB placed, total $69.10
```

Available promo codes in the demo: `SAVE10`, `WELCOME5`, `MUG3FOR2`.

## Use as a library

```python
from storefront import Inventory, Product, Cart, PercentOff

inv = Inventory()
inv.add_product(Product("SKU1", "Widget", 9.99), quantity=50)

cart = Cart(inv, tax_rate=0.07)
cart.add("SKU1", 3)
cart.apply(PercentOff("SPRING", 15))
order = cart.checkout()
print(order.total)
```

## Project layout

```
storefront/
  models.py      Product, CartItem, Order
  inventory.py   stock tracking
  cart.py        cart totals and checkout
  discounts.py   promo code strategies
  cli.py         interactive shell
data/catalog.json
tests/
```

## Tests

```bash
pip install -r requirements.txt
pytest
```

## License

MIT
