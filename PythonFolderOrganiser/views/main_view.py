import tkinter as tk
from tkinter import ttk


class MainView(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Python Folder Organiser")
        self.geometry("1200x680")
        self.minsize(980, 620)
        self.configure(bg="#eef2f7")

        self._setup_style()
        self._build_ui()

    def _setup_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("App.TFrame", background="#eef2f7")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Header.TLabel", font=("Segoe UI Semibold", 14), background="#eef2f7", foreground="#1f2937")
        style.configure("CardHeader.TLabel", font=("Segoe UI Semibold", 11), background="#ffffff", foreground="#111827")
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI Semibold", 10))

    def _build_ui(self):
        root = ttk.Frame(self, style="App.TFrame", padding=16)
        root.pack(fill="both", expand=True)

        topbar = ttk.Frame(root, style="App.TFrame")
        topbar.pack(fill="x", pady=(0, 14))
        ttk.Label(topbar, text="Folder organiser", style="Header.TLabel").pack(side="left")

        search_wrap = ttk.Frame(topbar, style="App.TFrame")
        search_wrap.pack(side="left", padx=(20, 0))
        ttk.Label(search_wrap, text="Pretraga foldera:").pack(side="left", padx=(0, 6))
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_wrap, textvariable=self.search_var, width=32)
        self.search_entry.pack(side="left", padx=(0, 6))
        self.btn_search = ttk.Button(search_wrap, text="Trazi")
        self.btn_search.pack(side="left")

        self.btn_add_category = ttk.Button(topbar, text="Dodaj kategoriju")
        self.btn_add_category.pack(side="right", padx=(8, 0))
        self.btn_add_folder = ttk.Button(topbar, text="Dodaj folder")
        self.btn_add_folder.pack(side="right")

        grid_area = ttk.Frame(root, style="App.TFrame")
        grid_area.pack(fill="both", expand=True)
        grid_area.columnconfigure(0, weight=1)
        grid_area.columnconfigure(1, weight=2)
        grid_area.rowconfigure(0, weight=1)

        left_card = ttk.Frame(grid_area, style="Card.TFrame", padding=12)
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        ttk.Label(left_card, text="Kategorije", style="CardHeader.TLabel").pack(anchor="w", pady=(0, 8))

        self.category_tree = ttk.Treeview(left_card, columns=("name", "hidden"), show="headings", selectmode="browse")
        self.category_tree.heading("name", text="Naziv")
        self.category_tree.heading("hidden", text="Skrivena")
        self.category_tree.column("name", width=280)
        self.category_tree.column("hidden", width=90, anchor="center")
        self.category_tree.pack(fill="both", expand=True)

        cat_actions = ttk.Frame(left_card, style="Card.TFrame")
        cat_actions.pack(fill="x", pady=(10, 0))
        self.btn_edit_category = ttk.Button(cat_actions, text="Izmijeni")
        self.btn_edit_category.pack(side="left")
        self.btn_hide_category = ttk.Button(cat_actions, text="Sakrij")
        self.btn_hide_category.pack(side="left", padx=(8, 0))

        right_card = ttk.Frame(grid_area, style="Card.TFrame", padding=12)
        right_card.grid(row=0, column=1, sticky="nsew")
        ttk.Label(right_card, text="Folderi", style="CardHeader.TLabel").pack(anchor="w", pady=(0, 8))

        folder_row = ttk.Frame(right_card, style="Card.TFrame")
        folder_row.pack(fill="both", expand=True)
        folder_row.columnconfigure(0, weight=1)
        folder_row.columnconfigure(1, weight=0)
        folder_row.rowconfigure(0, weight=1)

        self.folder_tree = ttk.Treeview(folder_row, columns=("name", "path", "dateAdded"), show="headings", selectmode="browse")
        self.folder_tree.heading("name", text="Naziv")
        self.folder_tree.heading("path", text="Putanja")
        self.folder_tree.heading("dateAdded", text="Datum")
        self.folder_tree.column("name", width=180)
        self.folder_tree.column("path", width=380)
        self.folder_tree.column("dateAdded", width=170, anchor="center")
        self.folder_tree.grid(row=0, column=0, sticky="nsew")

        button_col = ttk.Frame(folder_row, style="Card.TFrame")
        button_col.grid(row=0, column=1, sticky="ns", padx=(10, 0))
        self.btn_open_folder = ttk.Button(button_col, text="Otvori folder")
        self.btn_open_folder.pack(anchor="n", pady=(0, 8))
        self.btn_edit_folder = ttk.Button(button_col, text="Izmijeni")
        self.btn_edit_folder.pack(anchor="n", pady=(0, 8))
        self.btn_hide_folder = ttk.Button(button_col, text="Sakrij")
        self.btn_hide_folder.pack(anchor="n")
