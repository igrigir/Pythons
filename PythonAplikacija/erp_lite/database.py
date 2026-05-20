import hashlib
import sqlite3
from datetime import datetime

DB_FILE = "erp_lite.sqlite3"


class Database:
    def __init__(self, db_file=DB_FILE):
        self.db_file = db_file
        self.conn = sqlite3.connect(self.db_file)
        self.conn.row_factory = sqlite3.Row
        self.create_tables()
        self.seed_demo_data()

    def create_tables(self):
        cur = self.conn.cursor()
        cur.execute("PRAGMA foreign_keys = ON")

        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                full_name TEXT NOT NULL,
                image_path TEXT,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            )
        """)

        self.add_column_if_missing("users", "is_active", "INTEGER NOT NULL DEFAULT 1")

        cur.execute("""
            CREATE TABLE IF NOT EXISTS partners (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cipher TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                address TEXT,
                created_at TEXT NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cipher TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                description TEXT,
                dimensions TEXT,
                model_number TEXT,
                created_at TEXT NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT NOT NULL UNIQUE,
                partner_id INTEGER NOT NULL,
                invoice_date TEXT NOT NULL,
                note TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (partner_id) REFERENCES partners(id)
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS invoice_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                article_id INTEGER NOT NULL,
                quantity REAL NOT NULL,
                price REAL NOT NULL,
                FOREIGN KEY (invoice_id) REFERENCES invoices(id) ON DELETE CASCADE,
                FOREIGN KEY (article_id) REFERENCES articles(id)
            )
        """)

        self.conn.commit()

    def add_column_if_missing(self, table, column, definition):
        cur = self.conn.cursor()
        cur.execute(f"PRAGMA table_info({table})")
        columns = [row[1] for row in cur.fetchall()]
        if column not in columns:
            cur.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
            self.conn.commit()

    def seed_demo_data(self):
        cur = self.conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cur.execute("SELECT COUNT(*) AS count_rows FROM users")
        if cur.fetchone()["count_rows"] == 0:
            cur.execute(
                """
                INSERT INTO users (username, password_hash, full_name, image_path, is_active, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                ("admin", self.hash_password("admin"), "Admin User", "", 1, now),
            )

        cur.execute("SELECT COUNT(*) AS count_rows FROM partners")
        if cur.fetchone()["count_rows"] == 0:
            cur.executemany(
                """
                INSERT INTO partners (cipher, name, phone, email, address, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    ("00001", "ABC Company", "+387 61 111 222", "office@abc.com", "Sarajevo", now),
                    ("00002", "Box Partner", "+387 62 333 444", "info@boxpartner.com", "Visoko", now),
                    ("00003", "Test Customer", "+387 63 555 666", "test@example.com", "Zenica", now),
                ],
            )

        cur.execute("SELECT COUNT(*) AS count_rows FROM articles")
        if cur.fetchone()["count_rows"] == 0:
            cur.executemany(
                """
                INSERT INTO articles (cipher, name, description, dimensions, model_number, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    ("A-0001", "Chair", "Office chair", "60x60x110", "CH-100", now),
                    ("A-0002", "Table", "Office table", "140x80x75", "TB-200", now),
                    ("A-0003", "Monitor", "24 inch monitor", "24 inch", "MN-240", now),
                ],
            )

        self.conn.commit()

    def hash_password(self, password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def validate_login(self, username, password):
        return self.fetchone(
            """
            SELECT id, username, full_name, image_path
            FROM users
            WHERE username = ? AND password_hash = ? AND is_active = 1
            """,
            (username, self.hash_password(password)),
        )

    def execute(self, query, params=()):
        cur = self.conn.cursor()
        cur.execute(query, params)
        self.conn.commit()
        return cur

    def fetchall(self, query, params=()):
        cur = self.conn.cursor()
        cur.execute(query, params)
        return cur.fetchall()

    def fetchone(self, query, params=()):
        cur = self.conn.cursor()
        cur.execute(query, params)
        return cur.fetchone()
