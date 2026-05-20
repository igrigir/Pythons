from datetime import datetime


class UserService:
    def __init__(self, db):
        self.db = db

    def list_users(self, search=""):
        if search:
            return self.db.fetchall(
                "SELECT * FROM users WHERE username LIKE ? OR full_name LIKE ? ORDER BY id DESC",
                (f"%{search}%", f"%{search}%"),
            )
        return self.db.fetchall("SELECT * FROM users ORDER BY id DESC")

    def add_user(self, username, full_name, password_hash, image_path, is_active):
        self.db.execute(
            """
            INSERT INTO users (username, password_hash, full_name, image_path, is_active, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (username, password_hash, full_name, image_path, is_active, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )

    def update_user(self, user_id, username, full_name, image_path, is_active, password_hash=None):
        if password_hash:
            self.db.execute(
                "UPDATE users SET username=?, password_hash=?, full_name=?, image_path=?, is_active=? WHERE id=?",
                (username, password_hash, full_name, image_path, is_active, user_id),
            )
            return
        self.db.execute(
            "UPDATE users SET username=?, full_name=?, image_path=?, is_active=? WHERE id=?",
            (username, full_name, image_path, is_active, user_id),
        )

    def delete_user(self, user_id):
        self.db.execute("DELETE FROM users WHERE id=?", (user_id,))
