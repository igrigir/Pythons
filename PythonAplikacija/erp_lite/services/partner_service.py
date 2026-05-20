from datetime import datetime


class PartnerService:
    def __init__(self, db):
        self.db = db

    def list_partners(self, search=""):
        if search:
            return self.db.fetchall(
                "SELECT * FROM partners WHERE cipher LIKE ? OR name LIKE ? OR phone LIKE ? OR email LIKE ? OR address LIKE ? ORDER BY id DESC",
                tuple([f"%{search}%"] * 5),
            )
        return self.db.fetchall("SELECT * FROM partners ORDER BY id DESC")

    def add_partner(self, cipher, name, phone, email, address):
        self.db.execute(
            "INSERT INTO partners (cipher, name, phone, email, address, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (cipher, name, phone, email, address, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )

    def update_partner(self, partner_id, cipher, name, phone, email, address):
        self.db.execute(
            "UPDATE partners SET cipher=?, name=?, phone=?, email=?, address=? WHERE id=?",
            (cipher, name, phone, email, address, partner_id),
        )

    def delete_partner(self, partner_id):
        self.db.execute("DELETE FROM partners WHERE id=?", (partner_id,))

    def next_partner_cipher(self):
        row = self.db.fetchone("SELECT cipher FROM partners ORDER BY id DESC LIMIT 1")
        if not row:
            return "00001"
        try:
            return str(int(row["cipher"]) + 1).zfill(5)
        except ValueError:
            return datetime.now().strftime("%H%M%S")[:5]
