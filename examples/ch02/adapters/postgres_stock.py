"""One adapter that says out loud which protocol it implements."""

import psycopg

# region: adapter
from examples.ch02.core.stock import StockReader


class PostgresStock(StockReader):
    def __init__(self, conn: psycopg.Connection):
        self.conn = conn

    def stock(self, sku: str) -> tuple[int, int]:
        row = self.conn.execute(
            "SELECT on_hand, reserved FROM stock WHERE sku = %s", (sku,)
        ).fetchone()
        return row if row else (0, 0)
# endregion
