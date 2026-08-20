from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

from database.db import db
from models.product import Product


@dataclass
class CartItem:
    product_id: int
    name: str
    price: Decimal
    qty: int


class BillingService:
    def __init__(self) -> None:
        self.cart: list[CartItem] = []
        self.tax_rate = Decimal("0.08")

    def add_item(self, product: Product) -> None:
        for item in self.cart:
            if item.product_id == product.id:
                item.qty += 1
                return
        self.cart.append(
            CartItem(
                product_id=product.id,
                name=product.name,
                price=Decimal(product.price),
                qty=1,
            )
        )

    def remove_item(self, index: int) -> None:
        if 0 <= index < len(self.cart):
            del self.cart[index]

    def clear(self) -> None:
        self.cart.clear()

    def get_subtotal(self) -> Decimal:
        subtotal = sum((item.price * item.qty for item in self.cart), Decimal("0.00"))
        return subtotal.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def get_tax(self) -> Decimal:
        tax = self.get_subtotal() * self.tax_rate
        return tax.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def get_total(self) -> Decimal:
        total = self.get_subtotal() + self.get_tax()
        return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def checkout(self, cashier_id: int, customer_id: int | None = None) -> tuple[int, list[CartItem]]:
        if not self.cart:
            raise ValueError("Cart is empty.")

        cursor = db.cursor()
        total = self.get_total()
        receipt_items = [
            CartItem(item.product_id, item.name, item.price, item.qty)
            for item in self.cart
        ]

        try:
            for item in self.cart:
                cursor.execute(
                    "SELECT stock FROM products WHERE id = ?",
                    (item.product_id,),
                )
                stock_row = cursor.fetchone()
                if stock_row is None:
                    raise ValueError(f"Product ID {item.product_id} no longer exists.")
                current_stock = int(stock_row.stock)
                if current_stock < item.qty:
                    raise ValueError(
                        f"Insufficient stock for '{item.name}'. Available: {current_stock}, Requested: {item.qty}."
                    )

            cursor.execute(
                "INSERT INTO sales (total, cashier_id, customer_id) OUTPUT INSERTED.id VALUES (?, ?, ?)",
                (str(total), cashier_id, customer_id),
            )
            sale_id = int(cursor.fetchone()[0])

            for item in self.cart:
                cursor.execute(
                    """
                    INSERT INTO sale_items (sale_id, product_id, quantity, unit_price)
                    VALUES (?, ?, ?, ?)
                    """,
                    (sale_id, item.product_id, item.qty, str(item.price)),
                )
                cursor.execute(
                    "UPDATE products SET stock = stock - ? WHERE id = ?",
                    (item.qty, item.product_id),
                )

            db.commit()
            self.clear()
            return sale_id, receipt_items
        except Exception:
            db.rollback()
            raise
