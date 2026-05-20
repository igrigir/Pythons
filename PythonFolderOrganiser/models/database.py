import sqlite3
from datetime import datetime
from pathlib import Path


class Database:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_db(self):
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    description TEXT,
                    hidden INTEGER NOT NULL DEFAULT 0 CHECK(hidden IN (0,1))
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS folders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    categoryId INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    description TEXT,
                    path TEXT NOT NULL,
                    dateAdded TEXT NOT NULL,
                    hidden INTEGER NOT NULL DEFAULT 0 CHECK(hidden IN (0,1)),
                    FOREIGN KEY (categoryId) REFERENCES categories(id) ON DELETE CASCADE
                )
                """
            )

            folder_cols = [r["name"] for r in conn.execute("PRAGMA table_info(folders)").fetchall()]
            if "hidden" not in folder_cols:
                conn.execute("ALTER TABLE folders ADD COLUMN hidden INTEGER NOT NULL DEFAULT 0 CHECK(hidden IN (0,1))")

    def get_categories(self, folder_search: str | None = None):
        with self._connect() as conn:
            if folder_search and folder_search.strip():
                pattern = f"%{folder_search.strip()}%"
                return conn.execute(
                    """
                    SELECT DISTINCT c.id, c.name, c.description, c.hidden
                    FROM categories c
                    JOIN folders f ON f.categoryId = c.id
                    WHERE c.hidden = 0
                      AND f.hidden = 0
                      AND f.name LIKE ?
                    ORDER BY c.name
                    """,
                    (pattern,),
                ).fetchall()
            return conn.execute(
                "SELECT id, name, description, hidden FROM categories WHERE hidden = 0 ORDER BY name"
            ).fetchall()

    def get_category(self, category_id: int):
        with self._connect() as conn:
            return conn.execute(
                "SELECT id, name, description, hidden FROM categories WHERE id = ?",
                (category_id,),
            ).fetchone()

    def add_category(self, name: str, description: str, hidden: int):
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO categories (name, description, hidden) VALUES (?, ?, ?)",
                (name.strip(), description.strip(), hidden),
            )

    def update_category(self, category_id: int, name: str, description: str, hidden: int):
        with self._connect() as conn:
            conn.execute(
                "UPDATE categories SET name = ?, description = ?, hidden = ? WHERE id = ?",
                (name.strip(), description.strip(), hidden, category_id),
            )

    def hide_category(self, category_id: int):
        with self._connect() as conn:
            conn.execute("UPDATE categories SET hidden = 1 WHERE id = ?", (category_id,))

    def get_folder(self, folder_id: int):
        with self._connect() as conn:
            return conn.execute(
                "SELECT id, categoryId, name, description, path, dateAdded, hidden FROM folders WHERE id = ?",
                (folder_id,),
            ).fetchone()

    def get_folders_by_category(self, category_id: int, folder_search: str | None = None):
        with self._connect() as conn:
            if folder_search and folder_search.strip():
                pattern = f"%{folder_search.strip()}%"
                return conn.execute(
                    """
                    SELECT id, categoryId, name, description, path, dateAdded, hidden
                    FROM folders
                    WHERE categoryId = ? AND hidden = 0 AND name LIKE ?
                    ORDER BY name
                    """,
                    (category_id, pattern),
                ).fetchall()
            return conn.execute(
                """
                SELECT id, categoryId, name, description, path, dateAdded, hidden
                FROM folders
                WHERE categoryId = ? AND hidden = 0
                ORDER BY name
                """,
                (category_id,),
            ).fetchall()

    def add_folder(self, category_id: int, name: str, description: str, path: str):
        date_added = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO folders (categoryId, name, description, path, dateAdded, hidden)
                VALUES (?, ?, ?, ?, ?, 0)
                """,
                (category_id, name.strip(), description.strip(), path.strip(), date_added),
            )

    def update_folder(self, folder_id: int, category_id: int, name: str, description: str, path: str):
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE folders
                SET categoryId = ?, name = ?, description = ?, path = ?
                WHERE id = ?
                """,
                (category_id, name.strip(), description.strip(), path.strip(), folder_id),
            )

    def hide_folder(self, folder_id: int):
        with self._connect() as conn:
            conn.execute("UPDATE folders SET hidden = 1 WHERE id = ?", (folder_id,))
