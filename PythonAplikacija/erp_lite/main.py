import csv
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

try:
    from .database import Database
    from .services.user_service import UserService
    from .services.partner_service import PartnerService
    from .services.article_service import ArticleService
    from .services.invoice_service import InvoiceService
    from .views.dashboard_view import DashboardViewMixin
    from .views.users_view import UsersViewMixin
    from .views.partners_view import PartnersViewMixin
    from .views.articles_view import ArticlesViewMixin
    from .views.invoices_view import InvoicesViewMixin
    from .views.invoice_preview_view import InvoicePreviewViewMixin
except ImportError:
    from database import Database
    from services.user_service import UserService
    from services.partner_service import PartnerService
    from services.article_service import ArticleService
    from services.invoice_service import InvoiceService
    from views.dashboard_view import DashboardViewMixin
    from views.users_view import UsersViewMixin
    from views.partners_view import PartnersViewMixin
    from views.articles_view import ArticlesViewMixin
    from views.invoices_view import InvoicesViewMixin
    from views.invoice_preview_view import InvoicePreviewViewMixin

APP_TITLE = "Modern ERP Lite"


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


class ModernCrudApp(
    tk.Tk,
    DashboardViewMixin,
    UsersViewMixin,
    PartnersViewMixin,
    ArticlesViewMixin,
    InvoicesViewMixin,
    InvoicePreviewViewMixin,
):
    def __init__(self, logged_user, db):
        super().__init__()
        self.db = db
        self.logged_user = logged_user
        self.user_service = UserService(self.db)
        self.partner_service = PartnerService(self.db)
        self.article_service = ArticleService(self.db)
        self.invoice_service = InvoiceService(self.db)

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


if __name__ == "__main__":
    login_window = LoginWindow()
    login_window.mainloop()
