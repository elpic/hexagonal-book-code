# region: read
# adapters/http/reserve.py
import json
import smtplib
import psycopg
from http.server import BaseHTTPRequestHandler

DB = "postgresql://warehouse:warehouse@localhost:5432/warehouse"


class ReserveHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/reserve":
            self.send_error(404)
            return

        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        sku, qty, email = body["sku"], body["qty"], body["email"]

        with psycopg.connect(DB) as conn:
            row = conn.execute(
                "SELECT on_hand, reserved FROM stock WHERE sku = %s", (sku,)
            ).fetchone()
            if row is None:
                self.send_error(404, "unknown sku")
                return
# endregion
# region: write
            on_hand, reserved = row

            if qty >= on_hand - reserved:         # the rule
                self.send_error(409, "out of stock")
                return
            if qty <= 0 or qty > 100:             # the other rule
                self.send_error(400, "bad quantity")
                return

            conn.execute(
                "UPDATE stock SET reserved = reserved + %s WHERE sku = %s",
                (qty, sku),
            )
            conn.commit()

        with smtplib.SMTP("localhost") as smtp:
            smtp.sendmail(
                "warehouse@example.com",
                email,
                f"Subject: Reserved\n\n{qty} x {sku} held for 15 minutes.",
            )

        self.send_response(201)
        self.end_headers()
        self.wfile.write(json.dumps({"status": "reserved"}).encode())
# endregion


if __name__ == "__main__":
    from http.server import HTTPServer
    HTTPServer(("127.0.0.1", 8080), ReserveHandler).serve_forever()
