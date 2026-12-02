"""Fixtures for chapter 1: a database row, and a handler that does not mail."""

import threading
from http.server import HTTPServer

import psycopg
import pytest

import examples.ch01.reserve_handler as reserve_handler

DB = "postgresql://warehouse:warehouse@localhost:5432/warehouse"


class QuietSMTP:
    """Stands in for smtplib.SMTP: the endpoint mails after it commits."""

    sent = []

    def __init__(self, *args, **kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def sendmail(self, sender, to, message):
        QuietSMTP.sent.append((sender, to, message))


@pytest.fixture
def conn():
    with psycopg.connect(DB) as connection:
        yield connection


@pytest.fixture
def stock(conn):
    """One SKU with ten on the shelf and nothing held."""
    conn.execute("DELETE FROM reservations")
    conn.execute(
        "INSERT INTO stock (sku, on_hand, reserved) VALUES ('A-1', 10, 0) "
        "ON CONFLICT (sku) DO UPDATE SET on_hand = 10, reserved = 0"
    )
    conn.commit()
    yield conn


@pytest.fixture
def server(stock, monkeypatch):
    monkeypatch.setattr(reserve_handler.smtplib, "SMTP", QuietSMTP)
    httpd = HTTPServer(("127.0.0.1", 0), reserve_handler.ReserveHandler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()
    httpd.server_close()
