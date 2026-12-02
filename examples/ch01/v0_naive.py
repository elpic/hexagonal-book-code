def reserve(self):
    sku, qty, email = self.body["sku"], self.body["qty"], self.body["email"]
    self.db.decrement(sku, qty)
    send_email(email, sku, qty)
    return 201
