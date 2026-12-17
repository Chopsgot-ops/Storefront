"""Interactive command-line storefront.

Usage:  python -m storefront [--catalog data/catalog.json]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .cart import Cart
from .discounts import BuyXGetY, FixedOff, PercentOff
from .inventory import Inventory, OutOfStockError

PROMOS = {
    "SAVE10": PercentOff("SAVE10", 10),
    "WELCOME5": FixedOff("WELCOME5", 5, min_subtotal=25),
    "MUG3FOR2": BuyXGetY("MUG3FOR2", "MUG-01", buy=2, free=1),
}

HELP = """commands:
  list                 show catalog
  add <sku> [qty]      add item to cart
  remove <sku> [qty]   remove item from cart
  cart                 show cart totals
  promo <code>         apply a promo code
  checkout             place the order
  quit"""


def show_cart(cart: Cart) -> None:
    if not cart.items:
        print("  (cart is empty)")
        return
    for i in cart.items:
        print(f"  {i.product.sku:<8} {i.product.name:<22} x{i.quantity:<3} ${i.subtotal}")
    print(f"  subtotal ${cart.subtotal}  discount -${cart.discount}  tax ${cart.tax}  TOTAL ${cart.total}")


def main(argv=None) -> None:
    default = Path(__file__).resolve().parent.parent / "data" / "catalog.json"
    ap = argparse.ArgumentParser(description="Storefront CLI")
    ap.add_argument("--catalog", default=str(default))
    ap.add_argument("--orders-dir", default="orders")
    args = ap.parse_args(argv)

    inv = Inventory.from_json(args.catalog)
    cart = Cart(inv)
    print("Welcome to Storefront. Type 'help' for commands.")

    while True:
        try:
            parts = input("> ").strip().split()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not parts:
            continue
        cmd, *rest = parts
        try:
            if cmd == "help":
                print(HELP)
            elif cmd == "list":
                for p in inv.products():
                    print(f"  {p.sku:<8} {p.name:<22} ${p.price:<8} stock {inv.stock(p.sku)}")
            elif cmd == "add":
                cart.add(rest[0], int(rest[1]) if len(rest) > 1 else 1)
                show_cart(cart)
            elif cmd == "remove":
                cart.remove(rest[0], int(rest[1]) if len(rest) > 1 else None)
                show_cart(cart)
            elif cmd == "cart":
                show_cart(cart)
            elif cmd == "promo":
                code = rest[0].upper()
                if code not in PROMOS:
                    print("  invalid promo code")
                else:
                    cart.apply(PROMOS[code])
                    show_cart(cart)
            elif cmd == "checkout":
                order = cart.checkout()
                out = Path(args.orders_dir)
                out.mkdir(exist_ok=True)
                (out / f"{order.order_id}.json").write_text(json.dumps(order.to_dict(), indent=2))
                print(f"  order {order.order_id} placed, total ${order.total}")
            elif cmd in ("quit", "exit"):
                break
            else:
                print("  unknown command; type 'help'")
        except (KeyError, ValueError, IndexError, OutOfStockError) as e:
            print(f"  error: {e}")


if __name__ == "__main__":
    main()
