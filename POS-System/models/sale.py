from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass
class Sale:
    id: int
    total: Decimal
    sale_date: datetime
    cashier_id: int


@dataclass
class SaleItem:
    id: int
    sale_id: int
    product_id: int
    quantity: int
    unit_price: Decimal
