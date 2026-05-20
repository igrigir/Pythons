# file: modern_sqlite_crud_app.py
# Python Desktop CRUD SQLite Application
# Requirements: Python 3.x, standard library only
# Run: python modern_sqlite_crud_app.py

import csv
import hashlib
import os
import sqlite3
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

APP_TITLE = "Modern ERP Lite"
DB_FILE = "erp_lite.sqlite3"


class SimplePdfWriter:
    @staticmethod
    def escape(text):
        return str(text).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    @staticmethod
    def create_pdf(file_path, title, lines):
        y = 800
        content = ["BT", "/F1 16 Tf", f"50 {y} Td", f"({SimplePdfWriter.escape(title)}) Tj"]
        y -= 28
        content.append("/F1 10 Tf")
        for line in lines:
            safe_line = SimplePdfWriter.escape(line)
            content.append(f"50 {y} Td")
            content.append(f"({safe_line}) Tj")
            content.append(f"-50 {-y} Td")
            y -= 15
            if y < 50:
                break
        content.append("ET")
        stream = "\n".join(content)

        objects = []
        objects.append("1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj")
        objects.append("2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj")
        objects.append("3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj")
        objects.append("4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj")
        objects.append(f"5 0 obj << /Length {len(stream.encode('latin-1', errors='replace'))} >> stream\n{stream}\nendstream endobj")

        pdf = "%PDF-1.4\n"
        offsets = [0]
        for obj in objects:
            offsets.append(len(pdf.encode("latin-1", errors="replace")))
            pdf += obj + "\n"
        xref_position = len(pdf.encode("latin-1", errors="replace"))
        pdf += f"xref\n0 {len(objects) + 1}\n"
        pdf += "0000000000 65535 f \n"
        for offset in offsets[1:]:
            pdf += f"{offset:010d} 00000 n \n"
        pdf += f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_position}\n%%EOF"

        with open(file_path, "wb") as file:
            file.write(pdf.encode("latin-1", errors="replace"))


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
            cur.execute("""
                INSERT INTO users (username, password_hash, full_name, image_path, is_active, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, ("admin", self.hash_password("admin"), "Admin User", "", 1, now))

        cur.execute("SELECT COUNT(*) AS count_rows FROM partners")
        if cur.fetchone()["count_rows"] == 0:
            cur.executemany("""
                INSERT INTO partners (cipher, name, phone, email, address, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, [
                ("00001", "ABC Company", "+387 61 111 222", "office@abc.com", "Sarajevo", now),
                ("00002", "Box Partner", "+387 62 333 444", "info@boxpartner.com", "Visoko", now),
                ("00003", "Test Customer", "+387 63 555 666", "test@example.com", "Zenica", now),
            ])

        cur.execute("SELECT COUNT(*) AS count_rows FROM articles")
        if cur.fetchone()["count_rows"] == 0:
            cur.executemany("""
                INSERT INTO articles (cipher, name, description, dimensions, model_number, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, [
                ("A-0001", "Chair", "Office chair", "60x60x110", "CH-100", now),
                ("A-0002", "Table", "Office table", "140x80x75", "TB-200", now),
                ("A-0003", "Monitor", "24 inch monitor", "24 inch", "MN-240", now),
            ])

        self.conn.commit()

    def hash_password(self, password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def validate_login(self, username, password):
        return self.fetchone("""
            SELECT id, username, full_name, image_path
            FROM users
            WHERE username = ? AND password_hash = ? AND is_active = 1
        """, (username, self.hash_password(password)))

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


class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.title("Login")
        self.geometry("420x460")
        self.resizable(False, False)
        self.configure(bg="#f4f6f9")
        self.create_login_ui()

    def create_login_ui(self):
        container = tk.Frame(self, bg="#ffffff", highlightbackground="#e5e7eb", highlightthickness=1)
        container.place(relx=0.5, rely=0.5, anchor="center", width=340, height=360)

        avatar = tk.Canvas(container, width=76, height=76, bg="#ffffff", highlightthickness=0)
        avatar.create_oval(8, 8, 68, 68, fill="#2563eb", outline="#60a5fa", width=2)
        avatar.create_text(38, 38, text="ERP", fill="white", font=("Segoe UI", 13, "bold"))
        avatar.pack(pady=(28, 12))

        tk.Label(container, text="Modern ERP Lite", bg="#ffffff", fg="#111827", font=("Segoe UI", 18, "bold")).pack()
        tk.Label(container, text="Sign in to continue", bg="#ffffff", fg="#6b7280", font=("Segoe UI", 10)).pack(pady=(2, 18))

        form = tk.Frame(container, bg="#ffffff")
        form.pack(fill="x", padx=34)

        tk.Label(form, text="Username", bg="#ffffff", fg="#374151", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.username_entry = ttk.Entry(form)
        self.username_entry.pack(fill="x", pady=(4, 12))
        self.username_entry.insert(0, "admin")

        tk.Label(form, text="Password", bg="#ffffff", fg="#374151", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.password_entry = ttk.Entry(form, show="*")
        self.password_entry.pack(fill="x", pady=(4, 16))
        self.password_entry.insert(0, "admin")

        tk.Button(form, text="Login", command=self.login, bg="#2563eb", fg="#ffffff", activebackground="#1d4ed8", activeforeground="#ffffff", relief="flat", font=("Segoe UI", 11, "bold"), padx=12, pady=10, cursor="hand2").pack(fill="x")
        tk.Label(container, text="Demo user: admin / admin", bg="#ffffff", fg="#9ca3af", font=("Segoe UI", 9)).pack(pady=(16, 0))
        self.bind("<Return>", lambda event: self.login())
        self.username_entry.focus_set()

    def login(self):
        user = self.db.validate_login(self.username_entry.get().strip(), self.password_entry.get().strip())
        if not user:
            messagebox.showerror("Login failed", "Invalid username or password.")
            return
        logged_user = dict(user)
        self.destroy()
        app = ModernCrudApp(logged_user, self.db)
        app.mainloop()


class ModernCrudApp(tk.Tk):
    def __init__(self, logged_user, db):
        super().__init__()
        self.db = db
        self.logged_user = logged_user
        self.selected_user_id = None
        self.selected_partner_id = None
        self.selected_article_id = None
        self.selected_invoice_id = None
        self.invoice_items_temp = []
        self.dark_mode = False
        self.user_image_path = ""
        self.user_photo = None

        self.title(APP_TITLE)
        self.geometry("1250x760")
        self.minsize(1100, 680)
        self.configure(bg="#f4f6f9")
        self.style = ttk.Style(self)
        self.configure_styles()
        self.create_layout()
        self.show_dashboard()

    def colors(self):
        if self.dark_mode:
            return {
                "bg": "#111827", "card": "#1f2937", "text": "#f9fafb", "muted": "#9ca3af",
                "sidebar": "#030712", "sidebtn": "#111827", "line": "#374151", "accent": "#2563eb"
            }
        return {
            "bg": "#f4f6f9", "card": "#ffffff", "text": "#111827", "muted": "#6b7280",
            "sidebar": "#111827", "sidebtn": "#1f2937", "line": "#e5e7eb", "accent": "#2563eb"
        }

    def configure_styles(self):
        self.style.theme_use("clam")
        self.style.configure("Treeview", font=("Segoe UI", 10), rowheight=30)
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        self.style.configure("TButton", font=("Segoe UI", 10), padding=8)
        self.style.configure("TEntry", padding=6)
        self.style.configure("TCombobox", padding=6)

    def create_layout(self):
        c = self.colors()
        self.sidebar = tk.Frame(self, bg=c["sidebar"], width=230)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self.content = tk.Frame(self, bg=c["bg"])
        self.content.pack(side="right", fill="both", expand=True)
        self.create_user_panel()
        self.create_menu_buttons()

    def rebuild_layout(self):
        for widget in self.winfo_children():
            widget.destroy()
        self.configure(bg=self.colors()["bg"])
        self.create_layout()
        self.show_dashboard()

    def create_user_panel(self):
        c = self.colors()
        panel = tk.Frame(self.sidebar, bg=c["sidebar"])
        panel.pack(fill="x", pady=(18, 12), padx=18)

        self.avatar_canvas = tk.Canvas(panel, width=56, height=56, bg=c["sidebar"], highlightthickness=0)
        self.avatar_canvas.pack(side="left")
        self.draw_user_avatar(self.avatar_canvas, self.logged_user.get("image_path", ""))

        user_box = tk.Frame(panel, bg=c["sidebar"])
        user_box.pack(side="left", padx=12)
        tk.Label(user_box, text="Logged user", bg=c["sidebar"], fg="#9ca3af", font=("Segoe UI", 9)).pack(anchor="w")
        tk.Label(user_box, text=self.logged_user.get("full_name", "User"), bg=c["sidebar"], fg="#ffffff", font=("Segoe UI", 12, "bold")).pack(anchor="w")

        tk.Button(self.sidebar, text="Dark mode: ON" if self.dark_mode else "Dark mode: OFF", command=self.toggle_dark_mode, bg=c["sidebtn"], fg="#ffffff", relief="flat", font=("Segoe UI", 10, "bold"), padx=12, pady=8, cursor="hand2").pack(fill="x", padx=12, pady=(0, 8))
        tk.Button(self.sidebar, text="Logout", command=self.logout, bg="#991b1b", fg="#ffffff", relief="flat", font=("Segoe UI", 10, "bold"), padx=12, pady=8, cursor="hand2").pack(fill="x", padx=12, pady=(0, 12))

    def draw_user_avatar(self, canvas, image_path):
        c = self.colors()
        if image_path and os.path.exists(image_path):
            try:
                self.user_photo = tk.PhotoImage(file=image_path)
                canvas.create_image(28, 28, image=self.user_photo)
                return
            except Exception:
                pass
        canvas.create_oval(4, 4, 52, 52, fill=c["accent"], outline="#60a5fa", width=2)
        canvas.create_text(28, 28, text="U", fill="white", font=("Segoe UI", 18, "bold"))

    def create_menu_buttons(self):
        c = self.colors()
        menu_frame = tk.Frame(self.sidebar, bg=c["sidebar"])
        menu_frame.pack(fill="both", expand=True, padx=12, pady=(10, 0))
        buttons = [
            ("Dashboard", self.show_dashboard),
            ("Users", self.show_users),
            ("Partners", self.show_partners),
            ("Articles", self.show_articles),
            ("Invoices", self.show_invoices),
            ("Invoice Preview", self.show_invoice_preview),
        ]
        for text, command in buttons:
            tk.Button(menu_frame, text=text, command=command, bg=c["sidebtn"], fg="#ffffff", activebackground=c["accent"], activeforeground="#ffffff", relief="flat", font=("Segoe UI", 11, "bold"), anchor="w", padx=18, pady=12, cursor="hand2").pack(fill="x", pady=5)

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def page_title(self, title, subtitle=""):
        c = self.colors()
        header = tk.Frame(self.content, bg=c["bg"])
        header.pack(fill="x", padx=24, pady=(22, 10))
        tk.Label(header, text=title, bg=c["bg"], fg=c["text"], font=("Segoe UI", 22, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(header, text=subtitle, bg=c["bg"], fg=c["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 0))

    def create_card(self, parent):
        c = self.colors()
        card = tk.Frame(parent, bg=c["card"], highlightbackground=c["line"], highlightthickness=1)
        card.pack(fill="both", expand=True, padx=24, pady=12)
        return card

    def input_with_label(self, parent, label, row, col, show=None):
        c = self.colors()
        bg = parent.cget("bg")
        tk.Label(parent, text=label, bg=bg, fg=c["text"], font=("Segoe UI", 9, "bold")).grid(row=row, column=col, sticky="w", padx=6)
        entry = ttk.Entry(parent, width=24, show=show)
        entry.grid(row=row + 1, column=col, sticky="ew", padx=6, pady=(4, 10))
        return entry

    def set_entry(self, entry, value):
        entry.delete(0, tk.END)
        entry.insert(0, value if value is not None else "")

    def toggle_dark_mode(self):
        self.dark_mode = not self.dark_mode
        self.rebuild_layout()

    def logout(self):
        if messagebox.askyesno("Logout", "Do you want to logout?"):
            self.destroy()
            login_window = LoginWindow()
            login_window.mainloop()

    def export_tree_to_csv(self, tree, default_name):
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile=default_name, filetypes=[("CSV files", "*.csv")])
        if not file_path:
            return
        columns = tree["columns"]
        with open(file_path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file, delimiter=";")
            writer.writerow([str(col).upper() for col in columns])
            for item in tree.get_children():
                writer.writerow(tree.item(item, "values"))
        messagebox.showinfo("Export", "CSV file exported. You can open it in Excel.")

    # ---------------- Dashboard ----------------
    def show_dashboard(self):
        self.clear_content()
        c = self.colors()
        self.page_title("Dashboard", "Overview of partners, articles and invoices")
        top = tk.Frame(self.content, bg=c["bg"])
        top.pack(fill="x", padx=24, pady=10)
        partner_count = self.db.fetchone("SELECT COUNT(*) AS c FROM partners")["c"]
        article_count = self.db.fetchone("SELECT COUNT(*) AS c FROM articles")["c"]
        invoice_count = self.db.fetchone("SELECT COUNT(*) AS c FROM invoices")["c"]
        total_sales = self.db.fetchone("SELECT COALESCE(SUM(quantity * price), 0) AS total FROM invoice_items")["total"]
        self.metric_card(top, "Partners", partner_count, "Registered partners")
        self.metric_card(top, "Articles", article_count, "Article catalog")
        self.metric_card(top, "Invoices", invoice_count, "Created invoices")
        self.metric_card(top, "Sales", f"{total_sales:.2f}", "Total invoice amount")
        graph_card = self.create_card(self.content)
        tk.Label(graph_card, text="Simple Sales Chart", bg=c["card"], fg=c["text"], font=("Segoe UI", 15, "bold")).pack(anchor="w", padx=20, pady=(16, 6))
        canvas = tk.Canvas(graph_card, bg=c["card"], height=260, highlightthickness=0)
        canvas.pack(fill="both", expand=True, padx=20, pady=20)
        self.draw_dashboard_chart(canvas)

    def metric_card(self, parent, title, value, subtitle):
        c = self.colors()
        card = tk.Frame(parent, bg=c["card"], highlightbackground=c["line"], highlightthickness=1)
        card.pack(side="left", fill="both", expand=True, padx=6)
        tk.Label(card, text=title, bg=c["card"], fg=c["muted"], font=("Segoe UI", 10)).pack(anchor="w", padx=18, pady=(14, 0))
        tk.Label(card, text=str(value), bg=c["card"], fg=c["text"], font=("Segoe UI", 22, "bold")).pack(anchor="w", padx=18, pady=(4, 0))
        tk.Label(card, text=subtitle, bg=c["card"], fg=c["muted"], font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(0, 14))

    def draw_dashboard_chart(self, canvas):
        c = self.colors()
        data = self.db.fetchall("""
            SELECT i.invoice_number, COALESCE(SUM(ii.quantity * ii.price), 0) AS total
            FROM invoices i LEFT JOIN invoice_items ii ON ii.invoice_id = i.id
            GROUP BY i.id ORDER BY i.id DESC LIMIT 6
        """)
        if not data:
            canvas.create_text(350, 120, text="No invoice data yet.", fill=c["muted"], font=("Segoe UI", 12))
            return
        values = [row["total"] for row in data]
        max_value = max(values) if max(values) > 0 else 1
        for index, row in enumerate(data):
            value = row["total"]
            height = int((value / max_value) * 160)
            x1 = 40 + index * 115
            y1 = 210 - height
            x2 = x1 + 80
            canvas.create_rectangle(x1, y1, x2, 210, fill=c["accent"], outline="")
            canvas.create_text(x1 + 40, y1 - 12, text=f"{value:.0f}", fill=c["text"], font=("Segoe UI", 9, "bold"))
            canvas.create_text(x1 + 40, 230, text=row["invoice_number"], fill=c["muted"], font=("Segoe UI", 9))

    # ---------------- Users ----------------
    def show_users(self):
        self.clear_content()
        self.selected_user_id = None
        self.user_image_path = ""
        self.page_title("Users", "Manage application users and profile images")
        card = self.create_card(self.content)
        self.create_users_form(card)
        self.create_users_grid(card)
        self.load_users()

    def create_users_form(self, parent):
        c = self.colors()
        form = tk.Frame(parent, bg=c["card"])
        form.pack(fill="x", padx=20, pady=16)
        self.user_search = self.input_with_label(form, "Search", 0, 0)
        ttk.Button(form, text="Search", command=self.load_users).grid(row=1, column=2, padx=8)
        ttk.Button(form, text="Export Excel/CSV", command=lambda: self.export_tree_to_csv(self.users_tree, "users.csv")).grid(row=1, column=3, padx=8)
        self.user_username = self.input_with_label(form, "Username", 2, 0)
        self.user_full_name = self.input_with_label(form, "Full Name", 2, 1)
        self.user_password = self.input_with_label(form, "Password", 2, 2, show="*")
        self.user_active = tk.IntVar(value=1)
        tk.Checkbutton(form, text="Active", variable=self.user_active, bg=c["card"], fg=c["text"], selectcolor=c["card"]).grid(row=3, column=3, sticky="w", padx=6)
        self.user_image_label = tk.Label(form, text="No image selected", bg=c["card"], fg=c["muted"], font=("Segoe UI", 9))
        self.user_image_label.grid(row=4, column=0, columnspan=3, sticky="w", padx=6)
        ttk.Button(form, text="Choose Image", command=self.choose_user_image).grid(row=4, column=3, padx=8)
        btns = tk.Frame(form, bg=c["card"])
        btns.grid(row=5, column=0, columnspan=5, sticky="w", pady=(12, 0))
        ttk.Button(btns, text="Add", command=self.add_user).pack(side="left", padx=(0, 8))
        ttk.Button(btns, text="Update", command=self.update_user).pack(side="left", padx=8)
        ttk.Button(btns, text="Delete", command=self.delete_user).pack(side="left", padx=8)
        ttk.Button(btns, text="Clear", command=self.clear_user_form).pack(side="left", padx=8)

    def create_users_grid(self, parent):
        columns = ("id", "username", "full_name", "image_path", "active")
        self.users_tree = ttk.Treeview(parent, columns=columns, show="headings")
        for col in columns:
            self.users_tree.heading(col, text=col.upper())
        self.users_tree.column("id", width=60, anchor="center")
        self.users_tree.column("username", width=140)
        self.users_tree.column("full_name", width=220)
        self.users_tree.column("image_path", width=380)
        self.users_tree.column("active", width=80, anchor="center")
        self.users_tree.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.users_tree.bind("<<TreeviewSelect>>", self.on_user_select)

    def load_users(self):
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)
        search = self.user_search.get().strip() if hasattr(self, "user_search") else ""
        if search:
            rows = self.db.fetchall("SELECT * FROM users WHERE username LIKE ? OR full_name LIKE ? ORDER BY id DESC", (f"%{search}%", f"%{search}%"))
        else:
            rows = self.db.fetchall("SELECT * FROM users ORDER BY id DESC")
        for row in rows:
            self.users_tree.insert("", "end", values=(row["id"], row["username"], row["full_name"], row["image_path"] or "", "Yes" if row["is_active"] else "No"))

    def choose_user_image(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.gif"), ("All files", "*.*")])
        if path:
            self.user_image_path = path
            self.user_image_label.config(text=path)

    def add_user(self):
        username = self.user_username.get().strip()
        full_name = self.user_full_name.get().strip()
        password = self.user_password.get().strip()
        if not username or not full_name or not password:
            messagebox.showwarning("Validation", "Username, full name and password are required.")
            return
        try:
            self.db.execute("""
                INSERT INTO users (username, password_hash, full_name, image_path, is_active, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (username, self.db.hash_password(password), full_name, self.user_image_path, self.user_active.get(), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            self.clear_user_form()
            self.load_users()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists.")

    def update_user(self):
        if not self.selected_user_id:
            messagebox.showwarning("Selection", "Select a user first.")
            return
        username = self.user_username.get().strip()
        full_name = self.user_full_name.get().strip()
        password = self.user_password.get().strip()
        if not username or not full_name:
            messagebox.showwarning("Validation", "Username and full name are required.")
            return
        try:
            if password:
                self.db.execute("UPDATE users SET username=?, password_hash=?, full_name=?, image_path=?, is_active=? WHERE id=?", (username, self.db.hash_password(password), full_name, self.user_image_path, self.user_active.get(), self.selected_user_id))
            else:
                self.db.execute("UPDATE users SET username=?, full_name=?, image_path=?, is_active=? WHERE id=?", (username, full_name, self.user_image_path, self.user_active.get(), self.selected_user_id))
            if int(self.selected_user_id) == int(self.logged_user["id"]):
                self.logged_user["full_name"] = full_name
                self.logged_user["image_path"] = self.user_image_path
            self.clear_user_form()
            self.load_users()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists.")

    def delete_user(self):
        if not self.selected_user_id:
            messagebox.showwarning("Selection", "Select a user first.")
            return
        if int(self.selected_user_id) == int(self.logged_user["id"]):
            messagebox.showwarning("Delete", "You cannot delete currently logged user.")
            return
        if messagebox.askyesno("Delete", "Delete selected user?"):
            self.db.execute("DELETE FROM users WHERE id=?", (self.selected_user_id,))
            self.clear_user_form()
            self.load_users()

    def on_user_select(self, event):
        selected = self.users_tree.focus()
        if not selected:
            return
        values = self.users_tree.item(selected, "values")
        self.selected_user_id = values[0]
        self.user_image_path = values[3]
        self.set_entry(self.user_username, values[1])
        self.set_entry(self.user_full_name, values[2])
        self.set_entry(self.user_password, "")
        self.user_active.set(1 if values[4] == "Yes" else 0)
        self.user_image_label.config(text=self.user_image_path or "No image selected")

    def clear_user_form(self):
        self.selected_user_id = None
        self.user_image_path = ""
        for entry in [self.user_search, self.user_username, self.user_full_name, self.user_password]:
            self.set_entry(entry, "")
        self.user_active.set(1)
        self.user_image_label.config(text="No image selected")

    # ---------------- Partners ----------------
    def show_partners(self):
        self.clear_content()
        self.selected_partner_id = None
        self.page_title("Partners", "Manage business partners")
        card = self.create_card(self.content)
        self.create_partners_form(card)
        self.create_partners_grid(card)
        self.load_partners()

    def create_partners_form(self, parent):
        c = self.colors()
        form = tk.Frame(parent, bg=c["card"])
        form.pack(fill="x", padx=20, pady=16)
        self.partner_search = self.input_with_label(form, "Search", 0, 0)
        ttk.Button(form, text="Search", command=self.load_partners).grid(row=1, column=2, padx=8)
        ttk.Button(form, text="Export Excel/CSV", command=lambda: self.export_tree_to_csv(self.partners_tree, "partners.csv")).grid(row=1, column=3, padx=8)
        ttk.Button(form, text="Clear", command=self.clear_partner_form).grid(row=1, column=4, padx=8)
        self.partner_cipher = self.input_with_label(form, "Cipher", 2, 0)
        self.partner_name = self.input_with_label(form, "Name", 2, 1)
        self.partner_phone = self.input_with_label(form, "Phone", 2, 2)
        self.partner_email = self.input_with_label(form, "Email", 2, 3)
        self.partner_address = self.input_with_label(form, "Address", 2, 4)
        btns = tk.Frame(form, bg=c["card"])
        btns.grid(row=4, column=0, columnspan=5, sticky="w", pady=(12, 0))
        ttk.Button(btns, text="Add", command=self.add_partner).pack(side="left", padx=(0, 8))
        ttk.Button(btns, text="Update", command=self.update_partner).pack(side="left", padx=8)
        ttk.Button(btns, text="Delete", command=self.delete_partner).pack(side="left", padx=8)

    def create_partners_grid(self, parent):
        columns = ("id", "cipher", "name", "phone", "email", "address")
        self.partners_tree = ttk.Treeview(parent, columns=columns, show="headings")
        for col in columns:
            self.partners_tree.heading(col, text=col.upper())
        self.partners_tree.column("id", width=60, anchor="center")
        self.partners_tree.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.partners_tree.bind("<<TreeviewSelect>>", self.on_partner_select)

    def load_partners(self):
        for item in self.partners_tree.get_children():
            self.partners_tree.delete(item)
        search = self.partner_search.get().strip() if hasattr(self, "partner_search") else ""
        if search:
            rows = self.db.fetchall("SELECT * FROM partners WHERE cipher LIKE ? OR name LIKE ? OR phone LIKE ? OR email LIKE ? OR address LIKE ? ORDER BY id DESC", tuple([f"%{search}%"] * 5))
        else:
            rows = self.db.fetchall("SELECT * FROM partners ORDER BY id DESC")
        for row in rows:
            self.partners_tree.insert("", "end", values=(row["id"], row["cipher"], row["name"], row["phone"], row["email"], row["address"]))

    def add_partner(self):
        cipher = self.partner_cipher.get().strip() or self.next_partner_cipher()
        name = self.partner_name.get().strip()
        if not name:
            messagebox.showwarning("Validation", "Name is required.")
            return
        try:
            self.db.execute("INSERT INTO partners (cipher, name, phone, email, address, created_at) VALUES (?, ?, ?, ?, ?, ?)", (cipher, name, self.partner_phone.get(), self.partner_email.get(), self.partner_address.get(), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            self.clear_partner_form(); self.load_partners()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Partner cipher already exists.")

    def update_partner(self):
        if not self.selected_partner_id:
            messagebox.showwarning("Selection", "Select a partner first.")
            return
        self.db.execute("UPDATE partners SET cipher=?, name=?, phone=?, email=?, address=? WHERE id=?", (self.partner_cipher.get(), self.partner_name.get(), self.partner_phone.get(), self.partner_email.get(), self.partner_address.get(), self.selected_partner_id))
        self.clear_partner_form(); self.load_partners()

    def delete_partner(self):
        if not self.selected_partner_id:
            messagebox.showwarning("Selection", "Select a partner first.")
            return
        if messagebox.askyesno("Delete", "Delete selected partner?"):
            self.db.execute("DELETE FROM partners WHERE id=?", (self.selected_partner_id,))
            self.clear_partner_form(); self.load_partners()

    def on_partner_select(self, event):
        selected = self.partners_tree.focus()
        if not selected: return
        values = self.partners_tree.item(selected, "values")
        self.selected_partner_id = values[0]
        for entry, value in zip([self.partner_cipher, self.partner_name, self.partner_phone, self.partner_email, self.partner_address], values[1:]):
            self.set_entry(entry, value)

    def clear_partner_form(self):
        self.selected_partner_id = None
        for entry in [self.partner_search, self.partner_cipher, self.partner_name, self.partner_phone, self.partner_email, self.partner_address]:
            self.set_entry(entry, "")

    def next_partner_cipher(self):
        row = self.db.fetchone("SELECT cipher FROM partners ORDER BY id DESC LIMIT 1")
        if not row: return "00001"
        try: return str(int(row["cipher"]) + 1).zfill(5)
        except ValueError: return datetime.now().strftime("%H%M%S")[:5]

    # ---------------- Articles ----------------
    def show_articles(self):
        self.clear_content(); self.selected_article_id = None
        self.page_title("Articles", "Manage article catalog")
        card = self.create_card(self.content)
        self.create_articles_form(card); self.create_articles_grid(card); self.load_articles()

    def create_articles_form(self, parent):
        c = self.colors()
        form = tk.Frame(parent, bg=c["card"]); form.pack(fill="x", padx=20, pady=16)
        self.article_search = self.input_with_label(form, "Search", 0, 0)
        ttk.Button(form, text="Search", command=self.load_articles).grid(row=1, column=2, padx=8)
        ttk.Button(form, text="Export Excel/CSV", command=lambda: self.export_tree_to_csv(self.articles_tree, "articles.csv")).grid(row=1, column=3, padx=8)
        ttk.Button(form, text="Clear", command=self.clear_article_form).grid(row=1, column=4, padx=8)
        self.article_cipher = self.input_with_label(form, "Cipher", 2, 0)
        self.article_name = self.input_with_label(form, "Name", 2, 1)
        self.article_description = self.input_with_label(form, "Description", 2, 2)
        self.article_dimensions = self.input_with_label(form, "Dimensions", 2, 3)
        self.article_model_number = self.input_with_label(form, "Model Number", 2, 4)
        btns = tk.Frame(form, bg=c["card"]); btns.grid(row=4, column=0, columnspan=5, sticky="w", pady=(12, 0))
        ttk.Button(btns, text="Add", command=self.add_article).pack(side="left", padx=(0, 8))
        ttk.Button(btns, text="Update", command=self.update_article).pack(side="left", padx=8)
        ttk.Button(btns, text="Delete", command=self.delete_article).pack(side="left", padx=8)

    def create_articles_grid(self, parent):
        columns = ("id", "cipher", "name", "description", "dimensions", "model_number")
        self.articles_tree = ttk.Treeview(parent, columns=columns, show="headings")
        for col in columns: self.articles_tree.heading(col, text=col.upper())
        self.articles_tree.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.articles_tree.bind("<<TreeviewSelect>>", self.on_article_select)

    def load_articles(self):
        for item in self.articles_tree.get_children(): self.articles_tree.delete(item)
        search = self.article_search.get().strip() if hasattr(self, "article_search") else ""
        if search:
            rows = self.db.fetchall("SELECT * FROM articles WHERE cipher LIKE ? OR name LIKE ? OR description LIKE ? OR dimensions LIKE ? OR model_number LIKE ? ORDER BY id DESC", tuple([f"%{search}%"] * 5))
        else:
            rows = self.db.fetchall("SELECT * FROM articles ORDER BY id DESC")
        for row in rows:
            self.articles_tree.insert("", "end", values=(row["id"], row["cipher"], row["name"], row["description"], row["dimensions"], row["model_number"]))

    def add_article(self):
        if not self.article_cipher.get().strip() or not self.article_name.get().strip():
            messagebox.showwarning("Validation", "Cipher and name are required."); return
        try:
            self.db.execute("INSERT INTO articles (cipher, name, description, dimensions, model_number, created_at) VALUES (?, ?, ?, ?, ?, ?)", (self.article_cipher.get(), self.article_name.get(), self.article_description.get(), self.article_dimensions.get(), self.article_model_number.get(), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            self.clear_article_form(); self.load_articles()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Article cipher already exists.")

    def update_article(self):
        if not self.selected_article_id:
            messagebox.showwarning("Selection", "Select an article first."); return
        self.db.execute("UPDATE articles SET cipher=?, name=?, description=?, dimensions=?, model_number=? WHERE id=?", (self.article_cipher.get(), self.article_name.get(), self.article_description.get(), self.article_dimensions.get(), self.article_model_number.get(), self.selected_article_id))
        self.clear_article_form(); self.load_articles()

    def delete_article(self):
        if not self.selected_article_id:
            messagebox.showwarning("Selection", "Select an article first."); return
        if messagebox.askyesno("Delete", "Delete selected article?"):
            self.db.execute("DELETE FROM articles WHERE id=?", (self.selected_article_id,)); self.clear_article_form(); self.load_articles()

    def on_article_select(self, event):
        selected = self.articles_tree.focus()
        if not selected: return
        values = self.articles_tree.item(selected, "values")
        self.selected_article_id = values[0]
        for entry, value in zip([self.article_cipher, self.article_name, self.article_description, self.article_dimensions, self.article_model_number], values[1:]):
            self.set_entry(entry, value)

    def clear_article_form(self):
        self.selected_article_id = None
        for entry in [self.article_search, self.article_cipher, self.article_name, self.article_description, self.article_dimensions, self.article_model_number]: self.set_entry(entry, "")

    # ---------------- Invoices ----------------
    def show_invoices(self):
        self.clear_content(); self.selected_invoice_id = None; self.invoice_items_temp = []
        self.page_title("Invoices", "Create invoices with articles, quantity and price")
        card = self.create_card(self.content)
        self.create_invoice_form(card); self.create_invoice_items_form(card); self.create_invoice_grid(card); self.load_invoices()

    def create_invoice_form(self, parent):
        c = self.colors(); form = tk.Frame(parent, bg=c["card"]); form.pack(fill="x", padx=20, pady=16)
        self.invoice_number = self.input_with_label(form, "Invoice Number", 0, 0); self.set_entry(self.invoice_number, self.next_invoice_number())
        tk.Label(form, text="Partner", bg=c["card"], fg=c["text"], font=("Segoe UI", 9, "bold")).grid(row=0, column=1, sticky="w", padx=6)
        self.invoice_partner = ttk.Combobox(form, state="readonly", width=26); self.invoice_partner.grid(row=1, column=1, sticky="ew", padx=6, pady=(4, 10)); self.load_partner_combo()
        self.invoice_date = self.input_with_label(form, "Invoice Date", 0, 2); self.set_entry(self.invoice_date, datetime.now().strftime("%Y-%m-%d"))
        self.invoice_note = self.input_with_label(form, "Note", 0, 3)
        btns = tk.Frame(form, bg=c["card"]); btns.grid(row=2, column=0, columnspan=4, sticky="w", pady=(8, 0))
        ttk.Button(btns, text="Save Invoice", command=self.save_invoice).pack(side="left", padx=(0, 8))
        ttk.Button(btns, text="Delete Invoice", command=self.delete_invoice).pack(side="left", padx=8)
        ttk.Button(btns, text="Export PDF", command=self.export_selected_invoice_pdf).pack(side="left", padx=8)
        ttk.Button(btns, text="Export Excel/CSV", command=lambda: self.export_tree_to_csv(self.invoices_tree, "invoices.csv")).pack(side="left", padx=8)
        ttk.Button(btns, text="Clear", command=self.clear_invoice_form).pack(side="left", padx=8)

    def create_invoice_items_form(self, parent):
        c = self.colors(); wrapper = tk.Frame(parent, bg=c["card"], highlightbackground=c["line"], highlightthickness=1); wrapper.pack(fill="x", padx=20, pady=(0, 16))
        tk.Label(wrapper, text="Invoice Items", bg=c["card"], fg=c["text"], font=("Segoe UI", 13, "bold")).grid(row=0, column=0, columnspan=5, sticky="w", padx=12, pady=(10, 6))
        tk.Label(wrapper, text="Article", bg=c["card"], fg=c["text"], font=("Segoe UI", 9, "bold")).grid(row=1, column=0, sticky="w", padx=12)
        self.item_article = ttk.Combobox(wrapper, state="readonly", width=32); self.item_article.grid(row=2, column=0, padx=12, pady=(4, 10)); self.load_article_combo()
        self.item_quantity = self.input_with_label(wrapper, "Quantity", 1, 1); self.item_price = self.input_with_label(wrapper, "Price", 1, 2)
        ttk.Button(wrapper, text="Add Item", command=self.add_invoice_item_temp).grid(row=2, column=3, padx=12, pady=(4, 10))
        ttk.Button(wrapper, text="Remove Item", command=self.remove_invoice_item_temp).grid(row=2, column=4, padx=12, pady=(4, 10))
        columns = ("article_id", "article", "quantity", "price", "total")
        self.invoice_items_tree = ttk.Treeview(wrapper, columns=columns, show="headings", height=5)
        for col in columns: self.invoice_items_tree.heading(col, text=col.upper())
        self.invoice_items_tree.grid(row=3, column=0, columnspan=5, sticky="ew", padx=12, pady=(0, 12))

    def create_invoice_grid(self, parent):
        columns = ("id", "invoice_number", "partner", "invoice_date", "total")
        self.invoices_tree = ttk.Treeview(parent, columns=columns, show="headings")
        for col in columns: self.invoices_tree.heading(col, text=col.upper())
        self.invoices_tree.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.invoices_tree.bind("<<TreeviewSelect>>", self.on_invoice_select)

    def load_partner_combo(self):
        rows = self.db.fetchall("SELECT id, cipher, name FROM partners ORDER BY name")
        self.partner_combo_map = {}; values = []
        for row in rows:
            label = f"{row['id']} - {row['cipher']} - {row['name']}"; values.append(label); self.partner_combo_map[label] = row["id"]
        self.invoice_partner["values"] = values
        if values: self.invoice_partner.current(0)

    def load_article_combo(self):
        rows = self.db.fetchall("SELECT id, cipher, name FROM articles ORDER BY name")
        self.article_combo_map = {}; values = []
        for row in rows:
            label = f"{row['id']} - {row['cipher']} - {row['name']}"; values.append(label); self.article_combo_map[label] = row["id"]
        self.item_article["values"] = values
        if values: self.item_article.current(0)

    def add_invoice_item_temp(self):
        label = self.item_article.get()
        if not label: return
        try: quantity = float(self.item_quantity.get()); price = float(self.item_price.get())
        except ValueError:
            messagebox.showwarning("Validation", "Quantity and price must be numbers."); return
        self.invoice_items_temp.append({"article_id": self.article_combo_map[label], "article_name": label.split(" - ", 2)[2], "quantity": quantity, "price": price})
        self.refresh_invoice_items_temp(); self.set_entry(self.item_quantity, ""); self.set_entry(self.item_price, "")

    def remove_invoice_item_temp(self):
        selected = self.invoice_items_tree.focus()
        if selected:
            index = self.invoice_items_tree.index(selected)
            if 0 <= index < len(self.invoice_items_temp): del self.invoice_items_temp[index]
            self.refresh_invoice_items_temp()

    def refresh_invoice_items_temp(self):
        for item in self.invoice_items_tree.get_children(): self.invoice_items_tree.delete(item)
        for row in self.invoice_items_temp:
            total = row["quantity"] * row["price"]
            self.invoice_items_tree.insert("", "end", values=(row["article_id"], row["article_name"], f"{row['quantity']:.2f}", f"{row['price']:.2f}", f"{total:.2f}"))

    def save_invoice(self):
        number = self.invoice_number.get().strip(); partner_label = self.invoice_partner.get(); date_value = self.invoice_date.get().strip()
        if not number or not partner_label or not date_value or not self.invoice_items_temp:
            messagebox.showwarning("Validation", "Invoice number, partner, date and items are required."); return
        try:
            if self.selected_invoice_id:
                self.db.execute("UPDATE invoices SET invoice_number=?, partner_id=?, invoice_date=?, note=? WHERE id=?", (number, self.partner_combo_map[partner_label], date_value, self.invoice_note.get(), self.selected_invoice_id))
                self.db.execute("DELETE FROM invoice_items WHERE invoice_id=?", (self.selected_invoice_id,)); invoice_id = self.selected_invoice_id
            else:
                cur = self.db.execute("INSERT INTO invoices (invoice_number, partner_id, invoice_date, note, created_at) VALUES (?, ?, ?, ?, ?)", (number, self.partner_combo_map[partner_label], date_value, self.invoice_note.get(), datetime.now().strftime("%Y-%m-%d %H:%M:%S"))); invoice_id = cur.lastrowid
            for item in self.invoice_items_temp:
                self.db.execute("INSERT INTO invoice_items (invoice_id, article_id, quantity, price) VALUES (?, ?, ?, ?)", (invoice_id, item["article_id"], item["quantity"], item["price"]))
            self.clear_invoice_form(); self.load_invoices(); messagebox.showinfo("Saved", "Invoice saved successfully.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Invoice number already exists.")

    def load_invoices(self):
        for item in self.invoices_tree.get_children(): self.invoices_tree.delete(item)
        rows = self.db.fetchall("""
            SELECT i.id, i.invoice_number, p.name AS partner, i.invoice_date, COALESCE(SUM(ii.quantity * ii.price), 0) AS total
            FROM invoices i JOIN partners p ON p.id = i.partner_id LEFT JOIN invoice_items ii ON ii.invoice_id = i.id
            GROUP BY i.id ORDER BY i.id DESC
        """)
        for row in rows: self.invoices_tree.insert("", "end", values=(row["id"], row["invoice_number"], row["partner"], row["invoice_date"], f"{row['total']:.2f}"))

    def on_invoice_select(self, event):
        selected = self.invoices_tree.focus()
        if not selected: return
        invoice_id = self.invoices_tree.item(selected, "values")[0]
        self.selected_invoice_id = invoice_id
        invoice = self.db.fetchone("SELECT * FROM invoices WHERE id=?", (invoice_id,))
        self.set_entry(self.invoice_number, invoice["invoice_number"]); self.set_entry(self.invoice_date, invoice["invoice_date"]); self.set_entry(self.invoice_note, invoice["note"] or "")
        for label, partner_id in self.partner_combo_map.items():
            if partner_id == invoice["partner_id"]: self.invoice_partner.set(label); break
        rows = self.db.fetchall("SELECT ii.article_id, a.name AS article_name, ii.quantity, ii.price FROM invoice_items ii JOIN articles a ON a.id = ii.article_id WHERE ii.invoice_id=?", (invoice_id,))
        self.invoice_items_temp = [{"article_id": r["article_id"], "article_name": r["article_name"], "quantity": r["quantity"], "price": r["price"]} for r in rows]
        self.refresh_invoice_items_temp()

    def delete_invoice(self):
        if not self.selected_invoice_id:
            messagebox.showwarning("Selection", "Select an invoice first."); return
        if messagebox.askyesno("Delete", "Delete selected invoice?"):
            self.db.execute("DELETE FROM invoice_items WHERE invoice_id=?", (self.selected_invoice_id,)); self.db.execute("DELETE FROM invoices WHERE id=?", (self.selected_invoice_id,)); self.clear_invoice_form(); self.load_invoices()

    def clear_invoice_form(self):
        self.selected_invoice_id = None; self.invoice_items_temp = []
        self.set_entry(self.invoice_number, self.next_invoice_number()); self.set_entry(self.invoice_date, datetime.now().strftime("%Y-%m-%d")); self.set_entry(self.invoice_note, ""); self.set_entry(self.item_quantity, ""); self.set_entry(self.item_price, "")
        if self.invoice_partner["values"]: self.invoice_partner.current(0)
        if self.item_article["values"]: self.item_article.current(0)
        self.refresh_invoice_items_temp()

    def next_invoice_number(self):
        row = self.db.fetchone("SELECT id FROM invoices ORDER BY id DESC LIMIT 1")
        return f"INV-{(1 if not row else row['id'] + 1):05d}"

    def build_invoice_lines(self, invoice_id):
        invoice = self.db.fetchone("""
            SELECT i.*, p.cipher AS partner_cipher, p.name AS partner_name, p.phone, p.email, p.address
            FROM invoices i JOIN partners p ON p.id = i.partner_id WHERE i.id=?
        """, (invoice_id,))
        items = self.db.fetchall("""
            SELECT a.cipher, a.name, ii.quantity, ii.price, ii.quantity * ii.price AS total
            FROM invoice_items ii JOIN articles a ON a.id = ii.article_id WHERE ii.invoice_id=?
        """, (invoice_id,))
        total_sum = sum(row["total"] for row in items)
        lines = ["=" * 74, "INVOICE", "=" * 74, f"Invoice No: {invoice['invoice_number']}", f"Date: {invoice['invoice_date']}", "", "Partner", "-" * 74, f"Cipher: {invoice['partner_cipher']}", f"Name: {invoice['partner_name']}", f"Phone: {invoice['phone'] or ''}", f"Email: {invoice['email'] or ''}", f"Address: {invoice['address'] or ''}", "", f"{'Cipher':<10} {'Name':<25} {'Qty':>8} {'Price':>10} {'Total':>12}", "-" * 74]
        for item in items:
            lines.append(f"{item['cipher']:<10} {item['name']:<25} {item['quantity']:>8.2f} {item['price']:>10.2f} {item['total']:>12.2f}")
        lines += ["-" * 74, f"{'TOTAL':>58} {total_sum:>12.2f}", "=" * 74, f"Note: {invoice['note'] or ''}"]
        return invoice, lines

    def export_selected_invoice_pdf(self):
        if not self.selected_invoice_id:
            messagebox.showwarning("Selection", "Select an invoice first."); return
        invoice, lines = self.build_invoice_lines(self.selected_invoice_id)
        file_path = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=f"{invoice['invoice_number']}.pdf", filetypes=[("PDF files", "*.pdf")])
        if file_path:
            SimplePdfWriter.create_pdf(file_path, "INVOICE", lines)
            messagebox.showinfo("PDF", "PDF invoice exported.")

    # ---------------- Invoice Preview ----------------
    def show_invoice_preview(self):
        self.clear_content(); c = self.colors()
        self.page_title("Invoice Preview", "Select invoice and view printable preview")
        card = self.create_card(self.content)
        top = tk.Frame(card, bg=c["card"]); top.pack(fill="x", padx=20, pady=16)
        tk.Label(top, text="Invoice", bg=c["card"], fg=c["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
        self.preview_invoice_combo = ttk.Combobox(top, state="readonly", width=40); self.preview_invoice_combo.pack(side="left", padx=8)
        ttk.Button(top, text="Load Preview", command=self.load_invoice_preview).pack(side="left", padx=8)
        ttk.Button(top, text="Export PDF", command=self.export_preview_pdf).pack(side="left", padx=8)
        self.preview_text = tk.Text(card, bg=c["card"], fg=c["text"], font=("Consolas", 11), wrap="word", relief="flat")
        self.preview_text.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.load_preview_invoice_combo()

    def load_preview_invoice_combo(self):
        rows = self.db.fetchall("SELECT i.id, i.invoice_number, p.name AS partner FROM invoices i JOIN partners p ON p.id = i.partner_id ORDER BY i.id DESC")
        self.preview_invoice_map = {}; values = []
        for row in rows:
            label = f"{row['id']} - {row['invoice_number']} - {row['partner']}"; values.append(label); self.preview_invoice_map[label] = row["id"]
        self.preview_invoice_combo["values"] = values
        if values: self.preview_invoice_combo.current(0)

    def load_invoice_preview(self):
        label = self.preview_invoice_combo.get()
        if not label: return
        invoice_id = self.preview_invoice_map[label]
        invoice, lines = self.build_invoice_lines(invoice_id)
        self.preview_text.delete("1.0", tk.END); self.preview_text.insert(tk.END, "\n".join(lines))

    def export_preview_pdf(self):
        label = self.preview_invoice_combo.get()
        if not label:
            return
        invoice_id = self.preview_invoice_map[label]
        invoice, lines = self.build_invoice_lines(invoice_id)
        file_path = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=f"{invoice['invoice_number']}.pdf", filetypes=[("PDF files", "*.pdf")])
        if file_path:
            SimplePdfWriter.create_pdf(file_path, "INVOICE", lines)
            messagebox.showinfo("PDF", "PDF invoice exported.")


if __name__ == "__main__":
    login_window = LoginWindow()
    login_window.mainloop()
