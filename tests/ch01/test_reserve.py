"""The promises chapter 1 makes about the reservation endpoint."""

import json
import subprocess
import sys
import urllib.error
import urllib.request

from conftest import DB

import psycopg


def post(base, sku="A-1", qty=1, email="customer@example.com"):
    body = json.dumps({"sku": sku, "qty": qty, "email": email}).encode()
    request = urllib.request.Request(
        f"{base}/reserve", data=body, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(request) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code


def reserved(conn, sku="A-1"):
    return conn.execute(
        "SELECT reserved FROM stock WHERE sku = %s", (sku,)
    ).fetchone()[0]


def test_refuses_a_reservation_that_would_empty_the_shelf(server, stock):
    # Ten on the shelf, ten asked for: the endpoint keeps the last unit back.
    assert post(server, qty=10) == 409
    assert reserved(stock) == 0


def test_holds_stock_below_the_boundary(server, stock):
    assert post(server, qty=9) == 201
    assert reserved(stock) == 9


def test_unknown_sku_is_404(server, stock):
    assert post(server, sku="NOPE", qty=1) == 404


def test_a_bad_quantity_is_400(server, stock):
    assert post(server, qty=0) == 400


def run_job():
    subprocess.run(
        [sys.executable, "examples/ch01/release_expired.py"], check=True, cwd="."
    )


def hold(conn, sku, qty):
    conn.execute(
        "INSERT INTO stock (sku, on_hand, reserved) VALUES (%s, 10, %s) "
        "ON CONFLICT (sku) DO UPDATE SET on_hand = 10, reserved = EXCLUDED.reserved",
        (sku, qty),
    )
    conn.execute(
        "INSERT INTO reservations (sku, qty, expires_at) "
        "VALUES (%s, %s, now() - interval '1 minute')",
        (sku, qty),
    )
    conn.commit()


def reserved_of(sku):
    with psycopg.connect(DB) as fresh:
        row = fresh.execute(
            "SELECT reserved FROM stock WHERE sku = %s", (sku,)
        ).fetchone()
    assert row is not None
    return row[0]


def test_the_copied_guard_asks_the_wrong_question(stock):
    """This is the bug chapter 1 is about, executed.

    The job releases an expired hold only when `qty > on_hand - reserved`,
    which is the endpoint's question asked in the wrong place. A hold of four
    on a shelf of ten is not released, because 4 > 6 is false. A hold of eight
    on a shelf of ten is released, because 8 > 2 is true.

    Neither outcome has anything to do with whether the reservation expired.
    """
    hold(stock, "B-2", 4)
    run_job()
    assert reserved_of("B-2") == 4

    stock.execute("DELETE FROM reservations")
    hold(stock, "C-3", 8)
    run_job()
    assert reserved_of("C-3") == 0
