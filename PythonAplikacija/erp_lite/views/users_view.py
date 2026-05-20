import sqlite3
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog


class UsersViewMixin:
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
        rows = self.user_service.list_users(search)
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
            self.user_service.add_user(username, full_name, self.db.hash_password(password), self.user_image_path, self.user_active.get())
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
            self.user_service.update_user(
                self.selected_user_id,
                username,
                full_name,
                self.user_image_path,
                self.user_active.get(),
                self.db.hash_password(password) if password else None,
            )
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
            self.user_service.delete_user(self.selected_user_id)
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
