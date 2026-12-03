"""The adapter satisfies the protocol, and the rule does not know which one it got."""

import psycopg

from examples.ch02.adapters.postgres_stock import PostgresStock
from examples.ch02.core.stock import can_reserve

DB = "postgresql://warehouse:warehouse@localhost:5432/warehouse"


def test_the_rule_runs_against_the_real_adapter():
    with psycopg.connect(DB) as conn:
        conn.execute(
            "INSERT INTO stock (sku, on_hand, reserved) VALUES ('A-1', 10, 0) "
            "ON CONFLICT (sku) DO UPDATE SET on_hand = 10, reserved = 0"
        )
        conn.commit()

        stock = PostgresStock(conn)
        on_hand, reserved = stock.stock("A-1")

        assert can_reserve(on_hand, reserved, 9) is True
        assert can_reserve(on_hand, reserved, 10) is False
