from __future__ import annotations

from datetime import date as date_type

from database.db import db


def get_daily_sales(date: date_type | None = None):
    query_date = date or date_type.today()
    cursor = db.cursor()
    cursor.execute(
        """
        SELECT
            s.id,
            s.total,
            s.sale_date,
            u.username AS cashier
        FROM sales s
        INNER JOIN users u ON s.cashier_id = u.id
        WHERE CAST(s.sale_date AS DATE) = ?
        ORDER BY s.sale_date DESC
        """,
        (query_date,),
    )
    return cursor.fetchall()
