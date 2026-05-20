import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox


class PartnersViewMixin:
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
        rows = self.partner_service.list_partners(search)
        for row in rows:
            self.partners_tree.insert("", "end", values=(row["id"], row["cipher"], row["name"], row["phone"], row["email"], row["address"]))

    def add_partner(self):
        cipher = self.partner_cipher.get().strip() or self.partner_service.next_partner_cipher()
        name = self.partner_name.get().strip()
        if not name:
            messagebox.showwarning("Validation", "Name is required.")
            return
        try:
            self.partner_service.add_partner(cipher, name, self.partner_phone.get(), self.partner_email.get(), self.partner_address.get())
            self.clear_partner_form()
            self.load_partners()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Partner cipher already exists.")

    def update_partner(self):
        if not self.selected_partner_id:
            messagebox.showwarning("Selection", "Select a partner first.")
            return
        self.partner_service.update_partner(
            self.selected_partner_id,
            self.partner_cipher.get(),
            self.partner_name.get(),
            self.partner_phone.get(),
            self.partner_email.get(),
            self.partner_address.get(),
        )
        self.clear_partner_form()
        self.load_partners()

    def delete_partner(self):
        if not self.selected_partner_id:
            messagebox.showwarning("Selection", "Select a partner first.")
            return
        if messagebox.askyesno("Delete", "Delete selected partner?"):
            self.partner_service.delete_partner(self.selected_partner_id)
            self.clear_partner_form()
            self.load_partners()

    def on_partner_select(self, event):
        selected = self.partners_tree.focus()
        if not selected:
            return
        values = self.partners_tree.item(selected, "values")
        self.selected_partner_id = values[0]
        for entry, value in zip([self.partner_cipher, self.partner_name, self.partner_phone, self.partner_email, self.partner_address], values[1:]):
            self.set_entry(entry, value)

    def clear_partner_form(self):
        self.selected_partner_id = None
        for entry in [self.partner_search, self.partner_cipher, self.partner_name, self.partner_phone, self.partner_email, self.partner_address]:
            self.set_entry(entry, "")
