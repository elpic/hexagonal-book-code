import psycopg

DB = "postgresql://warehouse:warehouse@localhost:5432/warehouse"

conn = psycopg.connect(DB)


def expired_reservations(conn):
    return conn.execute(
        "SELECT sku, qty FROM reservations "
        "WHERE expires_at < now() AND released = false"
    ).fetchall()


# region: rule
# jobs/release_expired.py
for sku, qty in expired_reservations(conn):
    row = conn.execute(
        "SELECT on_hand, reserved FROM stock WHERE sku = %s", (sku,)
    ).fetchone()
    on_hand, reserved = row

    if qty > on_hand - reserved:      # copied from the endpoint, and changed
        conn.execute(
            "UPDATE stock SET reserved = reserved - %s WHERE sku = %s", (qty, sku)
        )
        conn.commit()
# endregion
