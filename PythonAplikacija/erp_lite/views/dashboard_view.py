import tkinter as tk


class DashboardViewMixin:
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
        data = self.db.fetchall(
            """
            SELECT i.invoice_number, COALESCE(SUM(ii.quantity * ii.price), 0) AS total
            FROM invoices i LEFT JOIN invoice_items ii ON ii.invoice_id = i.id
            GROUP BY i.id ORDER BY i.id DESC LIMIT 6
            """
        )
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
