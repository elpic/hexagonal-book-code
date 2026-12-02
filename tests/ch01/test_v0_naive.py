"""The first version, executed so the listing is not just a transcription."""

from types import SimpleNamespace

import examples.ch01.v0_naive as v0


class FakeDb:
    def __init__(self):
        self.decremented = []

    def decrement(self, sku, qty):
        self.decremented.append((sku, qty))


def test_the_first_version_does_the_whole_job(monkeypatch):
    mailed = []
    monkeypatch.setattr(v0, "send_email", lambda to, sku, qty: mailed.append((to, sku, qty)), raising=False)
    db = FakeDb()
    body = {"sku": "A-1", "qty": 2, "email": "customer@example.com"}

    status = v0.reserve(SimpleNamespace(body=body, db=db))

    assert status == 201
    assert db.decremented == [("A-1", 2)]
    assert mailed == [("customer@example.com", "A-1", 2)]
