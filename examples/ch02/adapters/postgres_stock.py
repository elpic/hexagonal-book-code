"""One adapter that happens to satisfy StockReader, without importing it."""

import psycopg


class PostgresStock:
    def __init__(self, conn: psycopg.Connection):
        self.conn = conn

    def stock(self, sku: str) -> tuple[int, int]:
        row = self.conn.execute(
            "SELECT on_hand, reserved FROM stock WHERE sku = %s", (sku,)
        ).fetchone()
        return row if row else (0, 0)
