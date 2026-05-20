import sqlite3
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

try:
    from ..pdf_writer import SimplePdfWriter
except ImportError:
    from pdf_writer import SimplePdfWriter


class InvoicesViewMixin:
    def show_invoices(self):
        self.clear_content()
        self.selected_invoice_id = None
        self.invoice_items_temp = []
        self.page_title("Invoices", "Create invoices with articles, quantity and price")
        card = self.create_card(self.content)
        self.create_invoice_form(card)
        self.create_invoice_items_form(card)
        self.create_invoice_grid(card)
        self.load_invoices()

    def create_invoice_form(self, parent):
        c = self.colors()
        form = tk.Frame(parent, bg=c["card"])
        form.pack(fill="x", padx=20, pady=16)
        self.invoice_number = self.input_with_label(form, "Invoice Number", 0, 0)
        self.set_entry(self.invoice_number, self.invoice_service.next_invoice_number())
        tk.Label(form, text="Partner", bg=c["card"], fg=c["text"], font=("Segoe UI", 9, "bold")).grid(row=0, column=1, sticky="w", padx=6)
        self.invoice_partner = ttk.Combobox(form, state="readonly", width=26)
        self.invoice_partner.grid(row=1, column=1, sticky="ew", padx=6, pady=(4, 10))
        self.load_partner_combo()
        self.invoice_date = self.input_with_label(form, "Invoice Date", 0, 2)
        self.set_entry(self.invoice_date, datetime.now().strftime("%Y-%m-%d"))
        self.invoice_note = self.input_with_label(form, "Note", 0, 3)
        btns = tk.Frame(form, bg=c["card"])
        btns.grid(row=2, column=0, columnspan=4, sticky="w", pady=(8, 0))
        ttk.Button(btns, text="Save Invoice", command=self.save_invoice).pack(side="left", padx=(0, 8))
        ttk.Button(btns, text="Delete Invoice", command=self.delete_invoice).pack(side="left", padx=8)
        ttk.Button(btns, text="Export PDF", command=self.export_selected_invoice_pdf).pack(side="left", padx=8)
        ttk.Button(btns, text="Export Excel/CSV", command=lambda: self.export_tree_to_csv(self.invoices_tree, "invoices.csv")).pack(side="left", padx=8)
        ttk.Button(btns, text="Clear", command=self.clear_invoice_form).pack(side="left", padx=8)

    def create_invoice_items_form(self, parent):
        c = self.colors()
        wrapper = tk.Frame(parent, bg=c["card"], highlightbackground=c["line"], highlightthickness=1)
        wrapper.pack(fill="x", padx=20, pady=(0, 16))
        tk.Label(wrapper, text="Invoice Items", bg=c["card"], fg=c["text"], font=("Segoe UI", 13, "bold")).grid(row=0, column=0, columnspan=5, sticky="w", padx=12, pady=(10, 6))
        tk.Label(wrapper, text="Article", bg=c["card"], fg=c["text"], font=("Segoe UI", 9, "bold")).grid(row=1, column=0, sticky="w", padx=12)
        self.item_article = ttk.Combobox(wrapper, state="readonly", width=32)
        self.item_article.grid(row=2, column=0, padx=12, pady=(4, 10))
        self.load_article_combo()
        self.item_quantity = self.input_with_label(wrapper, "Quantity", 1, 1)
        self.item_price = self.input_with_label(wrapper, "Price", 1, 2)
        ttk.Button(wrapper, text="Add Item", command=self.add_invoice_item_temp).grid(row=2, column=3, padx=12, pady=(4, 10))
        ttk.Button(wrapper, text="Remove Item", command=self.remove_invoice_item_temp).grid(row=2, column=4, padx=12, pady=(4, 10))
        columns = ("article_id", "article", "quantity", "price", "total")
        self.invoice_items_tree = ttk.Treeview(wrapper, columns=columns, show="headings", height=5)
        for col in columns:
            self.invoice_items_tree.heading(col, text=col.upper())
        self.invoice_items_tree.grid(row=3, column=0, columnspan=5, sticky="ew", padx=12, pady=(0, 12))

    def create_invoice_grid(self, parent):
        columns = ("id", "invoice_number", "partner", "invoice_date", "total")
        self.invoices_tree = ttk.Treeview(parent, columns=columns, show="headings")
        for col in columns:
            self.invoices_tree.heading(col, text=col.upper())
        self.invoices_tree.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.invoices_tree.bind("<<TreeviewSelect>>", self.on_invoice_select)

    def load_partner_combo(self):
        rows = self.db.fetchall("SELECT id, cipher, name FROM partners ORDER BY name")
        self.partner_combo_map = {}
        values = []
        for row in rows:
            label = f"{row['id']} - {row['cipher']} - {row['name']}"
            values.append(label)
            self.partner_combo_map[label] = row["id"]
        self.invoice_partner["values"] = values
        if values:
            self.invoice_partner.current(0)

    def load_article_combo(self):
        rows = self.db.fetchall("SELECT id, cipher, name FROM articles ORDER BY name")
        self.article_combo_map = {}
        values = []
        for row in rows:
            label = f"{row['id']} - {row['cipher']} - {row['name']}"
            values.append(label)
            self.article_combo_map[label] = row["id"]
        self.item_article["values"] = values
        if values:
            self.item_article.current(0)

    def add_invoice_item_temp(self):
        label = self.item_article.get()
        if not label:
            return
        try:
            quantity = float(self.item_quantity.get())
            price = float(self.item_price.get())
        except ValueError:
            messagebox.showwarning("Validation", "Quantity and price must be numbers.")
            return
        self.invoice_items_temp.append({"article_id": self.article_combo_map[label], "article_name": label.split(" - ", 2)[2], "quantity": quantity, "price": price})
        self.refresh_invoice_items_temp()
        self.set_entry(self.item_quantity, "")
        self.set_entry(self.item_price, "")

    def remove_invoice_item_temp(self):
        selected = self.invoice_items_tree.focus()
        if selected:
            index = self.invoice_items_tree.index(selected)
            if 0 <= index < len(self.invoice_items_temp):
                del self.invoice_items_temp[index]
            self.refresh_invoice_items_temp()

    def refresh_invoice_items_temp(self):
        for item in self.invoice_items_tree.get_children():
            self.invoice_items_tree.delete(item)
        for row in self.invoice_items_temp:
            total = row["quantity"] * row["price"]
            self.invoice_items_tree.insert("", "end", values=(row["article_id"], row["article_name"], f"{row['quantity']:.2f}", f"{row['price']:.2f}", f"{total:.2f}"))

    def save_invoice(self):
        number = self.invoice_number.get().strip()
        partner_label = self.invoice_partner.get()
        date_value = self.invoice_date.get().strip()
        if not number or not partner_label or not date_value or not self.invoice_items_temp:
            messagebox.showwarning("Validation", "Invoice number, partner, date and items are required.")
            return
        try:
            self.invoice_service.save_invoice(
                self.selected_invoice_id,
                number,
                self.partner_combo_map[partner_label],
                date_value,
                self.invoice_note.get(),
                self.invoice_items_temp,
            )
            self.clear_invoice_form()
            self.load_invoices()
            messagebox.showinfo("Saved", "Invoice saved successfully.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Invoice number already exists.")

    def load_invoices(self):
        for item in self.invoices_tree.get_children():
            self.invoices_tree.delete(item)
        rows = self.invoice_service.list_invoices()
        for row in rows:
            self.invoices_tree.insert("", "end", values=(row["id"], row["invoice_number"], row["partner"], row["invoice_date"], f"{row['total']:.2f}"))

    def on_invoice_select(self, event):
        selected = self.invoices_tree.focus()
        if not selected:
            return
        invoice_id = self.invoices_tree.item(selected, "values")[0]
        self.selected_invoice_id = invoice_id
        invoice = self.db.fetchone("SELECT * FROM invoices WHERE id=?", (invoice_id,))
        self.set_entry(self.invoice_number, invoice["invoice_number"])
        self.set_entry(self.invoice_date, invoice["invoice_date"])
        self.set_entry(self.invoice_note, invoice["note"] or "")
        for label, partner_id in self.partner_combo_map.items():
            if partner_id == invoice["partner_id"]:
                self.invoice_partner.set(label)
                break
        rows = self.db.fetchall(
            "SELECT ii.article_id, a.name AS article_name, ii.quantity, ii.price FROM invoice_items ii JOIN articles a ON a.id = ii.article_id WHERE ii.invoice_id=?",
            (invoice_id,),
        )
        self.invoice_items_temp = [{"article_id": r["article_id"], "article_name": r["article_name"], "quantity": r["quantity"], "price": r["price"]} for r in rows]
        self.refresh_invoice_items_temp()

    def delete_invoice(self):
        if not self.selected_invoice_id:
            messagebox.showwarning("Selection", "Select an invoice first.")
            return
        if messagebox.askyesno("Delete", "Delete selected invoice?"):
            self.invoice_service.delete_invoice(self.selected_invoice_id)
            self.clear_invoice_form()
            self.load_invoices()

    def clear_invoice_form(self):
        self.selected_invoice_id = None
        self.invoice_items_temp = []
        self.set_entry(self.invoice_number, self.invoice_service.next_invoice_number())
        self.set_entry(self.invoice_date, datetime.now().strftime("%Y-%m-%d"))
        self.set_entry(self.invoice_note, "")
        self.set_entry(self.item_quantity, "")
        self.set_entry(self.item_price, "")
        if self.invoice_partner["values"]:
            self.invoice_partner.current(0)
        if self.item_article["values"]:
            self.item_article.current(0)
        self.refresh_invoice_items_temp()

    def build_invoice_lines(self, invoice_id):
        invoice = self.db.fetchone(
            """
            SELECT i.*, p.cipher AS partner_cipher, p.name AS partner_name, p.phone, p.email, p.address
            FROM invoices i JOIN partners p ON p.id = i.partner_id WHERE i.id=?
            """,
            (invoice_id,),
        )
        items = self.db.fetchall(
            """
            SELECT a.cipher, a.name, ii.quantity, ii.price, ii.quantity * ii.price AS total
            FROM invoice_items ii JOIN articles a ON a.id = ii.article_id WHERE ii.invoice_id=?
            """,
            (invoice_id,),
        )
        total_sum = sum(row["total"] for row in items)
        lines = [
            "=" * 74,
            "INVOICE",
            "=" * 74,
            f"Invoice No: {invoice['invoice_number']}",
            f"Date: {invoice['invoice_date']}",
            "",
            "Partner",
            "-" * 74,
            f"Cipher: {invoice['partner_cipher']}",
            f"Name: {invoice['partner_name']}",
            f"Phone: {invoice['phone'] or ''}",
            f"Email: {invoice['email'] or ''}",
            f"Address: {invoice['address'] or ''}",
            "",
            f"{'Cipher':<10} {'Name':<25} {'Qty':>8} {'Price':>10} {'Total':>12}",
            "-" * 74,
        ]
        for item in items:
            lines.append(f"{item['cipher']:<10} {item['name']:<25} {item['quantity']:>8.2f} {item['price']:>10.2f} {item['total']:>12.2f}")
        lines += ["-" * 74, f"{'TOTAL':>58} {total_sum:>12.2f}", "=" * 74, f"Note: {invoice['note'] or ''}"]
        return invoice, lines

    def export_selected_invoice_pdf(self):
        if not self.selected_invoice_id:
            messagebox.showwarning("Selection", "Select an invoice first.")
            return
        invoice, lines = self.build_invoice_lines(self.selected_invoice_id)
        file_path = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=f"{invoice['invoice_number']}.pdf", filetypes=[("PDF files", "*.pdf")])
        if file_path:
            SimplePdfWriter.create_pdf(file_path, "INVOICE", lines)
            messagebox.showinfo("PDF", "PDF invoice exported.")




