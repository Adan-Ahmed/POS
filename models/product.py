from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any


@dataclass
class Product:
    id: int
    name: str
    price: Decimal
    stock: int
    barcode: str | None = None

    @staticmethod
    def from_row(row: Any) -> "Product":
        return Product(
            id=int(row.id),
            name=str(row.name),
            price=Decimal(row.price),
            stock=int(row.stock),
            barcode=row.barcode,
        )
