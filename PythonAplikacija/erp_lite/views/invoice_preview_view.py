import tkinter as tk
from tkinter import ttk, filedialog

try:
    from ..pdf_writer import SimplePdfWriter
except ImportError:
    from pdf_writer import SimplePdfWriter


class InvoicePreviewViewMixin:
    def show_invoice_preview(self):
        self.clear_content()
        c = self.colors()
        self.page_title("Invoice Preview", "Select invoice and view printable preview")
        card = self.create_card(self.content)
        top = tk.Frame(card, bg=c["card"])
        top.pack(fill="x", padx=20, pady=16)
        tk.Label(top, text="Invoice", bg=c["card"], fg=c["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
        self.preview_invoice_combo = ttk.Combobox(top, state="readonly", width=40)
        self.preview_invoice_combo.pack(side="left", padx=8)
        ttk.Button(top, text="Load Preview", command=self.load_invoice_preview).pack(side="left", padx=8)
        ttk.Button(top, text="Export PDF", command=self.export_preview_pdf).pack(side="left", padx=8)
        self.preview_text = tk.Text(card, bg=c["card"], fg=c["text"], font=("Consolas", 11), wrap="word", relief="flat")
        self.preview_text.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.load_preview_invoice_combo()

    def load_preview_invoice_combo(self):
        rows = self.db.fetchall("SELECT i.id, i.invoice_number, p.name AS partner FROM invoices i JOIN partners p ON p.id = i.partner_id ORDER BY i.id DESC")
        self.preview_invoice_map = {}
        values = []
        for row in rows:
            label = f"{row['id']} - {row['invoice_number']} - {row['partner']}"
            values.append(label)
            self.preview_invoice_map[label] = row["id"]
        self.preview_invoice_combo["values"] = values
        if values:
            self.preview_invoice_combo.current(0)

    def load_invoice_preview(self):
        label = self.preview_invoice_combo.get()
        if not label:
            return
        invoice_id = self.preview_invoice_map[label]
        _, lines = self.build_invoice_lines(invoice_id)
        self.preview_text.delete("1.0", tk.END)
        self.preview_text.insert(tk.END, "\n".join(lines))

    def export_preview_pdf(self):
        label = self.preview_invoice_combo.get()
        if not label:
            return
        invoice_id = self.preview_invoice_map[label]
        invoice, lines = self.build_invoice_lines(invoice_id)
        file_path = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=f"{invoice['invoice_number']}.pdf", filetypes=[("PDF files", "*.pdf")])
        if file_path:
            SimplePdfWriter.create_pdf(file_path, "INVOICE", lines)




