from datetime import datetime


class InvoiceService:
    def __init__(self, db):
        self.db = db

    def save_invoice(self, invoice_id, number, partner_id, invoice_date, note, items):
        if invoice_id:
            self.db.execute(
                "UPDATE invoices SET invoice_number=?, partner_id=?, invoice_date=?, note=? WHERE id=?",
                (number, partner_id, invoice_date, note, invoice_id),
            )
            self.db.execute("DELETE FROM invoice_items WHERE invoice_id=?", (invoice_id,))
            target_id = invoice_id
        else:
            cur = self.db.execute(
                "INSERT INTO invoices (invoice_number, partner_id, invoice_date, note, created_at) VALUES (?, ?, ?, ?, ?)",
                (number, partner_id, invoice_date, note, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            )
            target_id = cur.lastrowid

        for item in items:
            self.db.execute(
                "INSERT INTO invoice_items (invoice_id, article_id, quantity, price) VALUES (?, ?, ?, ?)",
                (target_id, item["article_id"], item["quantity"], item["price"]),
            )
        return target_id

    def list_invoices(self):
        return self.db.fetchall(
            """
            SELECT i.id, i.invoice_number, p.name AS partner, i.invoice_date, COALESCE(SUM(ii.quantity * ii.price), 0) AS total
            FROM invoices i JOIN partners p ON p.id = i.partner_id LEFT JOIN invoice_items ii ON ii.invoice_id = i.id
            GROUP BY i.id ORDER BY i.id DESC
            """
        )

    def next_invoice_number(self):
        row = self.db.fetchone("SELECT id FROM invoices ORDER BY id DESC LIMIT 1")
        return f"INV-{(1 if not row else row['id'] + 1):05d}"

    def delete_invoice(self, invoice_id):
        self.db.execute("DELETE FROM invoice_items WHERE invoice_id=?", (invoice_id,))
        self.db.execute("DELETE FROM invoices WHERE id=?", (invoice_id,))
