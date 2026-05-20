from datetime import datetime


class ArticleService:
    def __init__(self, db):
        self.db = db

    def list_articles(self, search=""):
        if search:
            return self.db.fetchall(
                "SELECT * FROM articles WHERE cipher LIKE ? OR name LIKE ? OR description LIKE ? OR dimensions LIKE ? OR model_number LIKE ? ORDER BY id DESC",
                tuple([f"%{search}%"] * 5),
            )
        return self.db.fetchall("SELECT * FROM articles ORDER BY id DESC")

    def add_article(self, cipher, name, description, dimensions, model_number):
        self.db.execute(
            "INSERT INTO articles (cipher, name, description, dimensions, model_number, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (cipher, name, description, dimensions, model_number, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )

    def update_article(self, article_id, cipher, name, description, dimensions, model_number):
        self.db.execute(
            "UPDATE articles SET cipher=?, name=?, description=?, dimensions=?, model_number=? WHERE id=?",
            (cipher, name, description, dimensions, model_number, article_id),
        )

    def delete_article(self, article_id):
        self.db.execute("DELETE FROM articles WHERE id=?", (article_id,))
