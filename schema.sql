-- The stock table from chapter 1: a counter, not a set of reservations.
CREATE TABLE IF NOT EXISTS stock (
    sku      TEXT PRIMARY KEY,
    on_hand  INTEGER NOT NULL,
    reserved INTEGER NOT NULL DEFAULT 0
);

-- The table chapter 1 section 3 says the expiry change needs: one row per
-- reservation, so a reservation can be found, timed out and released.
CREATE TABLE IF NOT EXISTS reservations (
    id         BIGSERIAL PRIMARY KEY,
    sku        TEXT NOT NULL REFERENCES stock (sku),
    qty        INTEGER NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    released   BOOLEAN NOT NULL DEFAULT false
);

INSERT INTO stock (sku, on_hand, reserved)
VALUES ('A-1', 10, 0)
ON CONFLICT (sku) DO UPDATE SET on_hand = 10, reserved = 0;
