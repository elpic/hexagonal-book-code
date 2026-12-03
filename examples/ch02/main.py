"""The wiring, which is the only file that knows both halves exist."""

import psycopg

from examples.ch02.adapters.postgres_stock import PostgresStock
from examples.ch02.core.stock import can_reserve

DB = "postgresql://warehouse:warehouse@localhost:5432/warehouse"

with psycopg.connect(DB) as conn:
    stock = PostgresStock(conn)
    on_hand, reserved = stock.stock("A-1")
    print(can_reserve(on_hand, reserved, 9))
