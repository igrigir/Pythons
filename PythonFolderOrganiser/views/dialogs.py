import tkinter as tk
from tkinter import filedialog, messagebox, ttk


class CategoryDialog(tk.Toplevel):
    def __init__(self, parent, title: str, initial=None):
        super().__init__(parent)
        self.title(title)
        self.result = None
        self.resizable(False, False)
        self.configure(bg="#f5f7fa")

        initial = initial or {"name": "", "description": "", "hidden": 0}
        self.name_var = tk.StringVar(value=initial["name"])
        self.hidden_var = tk.BooleanVar(value=(initial["hidden"] == 1))

        container = ttk.Frame(self, padding=16)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="Naziv").grid(row=0, column=0, sticky="w", pady=(0, 6))
        ttk.Entry(container, textvariable=self.name_var, width=40).grid(row=1, column=0, sticky="ew", pady=(0, 10))

        ttk.Label(container, text="Opis").grid(row=2, column=0, sticky="w", pady=(0, 6))
        self.desc_text = tk.Text(container, width=40, height=5)
        self.desc_text.grid(row=3, column=0, sticky="ew", pady=(0, 10))
        self.desc_text.insert("1.0", initial["description"])

        ttk.Checkbutton(container, text="Skrivena kategorija", variable=self.hidden_var).grid(row=4, column=0, sticky="w")

        actions = ttk.Frame(container)
        actions.grid(row=5, column=0, sticky="e", pady=(12, 0))
        ttk.Button(actions, text="Otkazi", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(actions, text="Sacuvaj", command=self._save).pack(side="right")

        container.columnconfigure(0, weight=1)
        self.transient(parent)
        self.grab_set()
        self.wait_visibility()
        self._center(parent)
        self.focus()

    def _center(self, parent):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (width // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (height // 2)
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")

    def _save(self):
        name = self.name_var.get().strip()
        description = self.desc_text.get("1.0", "end").strip()

        if not name:
            messagebox.showwarning("Validacija", "Naziv kategorije je obavezan.", parent=self)
            return

        self.result = {
            "name": name,
            "description": description,
            "hidden": 1 if self.hidden_var.get() else 0,
        }
        self.destroy()


class FolderDialog(tk.Toplevel):
    def __init__(self, parent, categories, title: str, initial=None):
        super().__init__(parent)
        self.title(title)
        self.result = None
        self.resizable(False, False)
        self.configure(bg="#f5f7fa")

        initial = initial or {"category_id": None, "name": "", "description": "", "path": ""}
        self.category_map = {row["name"]: row["id"] for row in categories}
        self.category_names = list(self.category_map.keys())

        self.category_var = tk.StringVar()
        self.name_var = tk.StringVar(value=initial["name"])
        self.path_var = tk.StringVar(value=initial["path"])

        container = ttk.Frame(self, padding=16)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="Kategorija").grid(row=0, column=0, sticky="w", pady=(0, 6))
        self.category_box = ttk.Combobox(
            container,
            textvariable=self.category_var,
            values=self.category_names,
            state="readonly",
            width=38,
        )
        self.category_box.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        if self.category_names:
            selected_index = 0
            if initial["category_id"] is not None:
                for idx, row in enumerate(categories):
                    if row["id"] == initial["category_id"]:
                        selected_index = idx
                        break
            self.category_box.current(selected_index)

        ttk.Label(container, text="Naziv foldera").grid(row=2, column=0, sticky="w", pady=(0, 6))
        ttk.Entry(container, textvariable=self.name_var, width=40).grid(row=3, column=0, sticky="ew", pady=(0, 10))

        ttk.Label(container, text="Opis").grid(row=4, column=0, sticky="w", pady=(0, 6))
        self.desc_text = tk.Text(container, width=40, height=4)
        self.desc_text.grid(row=5, column=0, sticky="ew", pady=(0, 10))
        self.desc_text.insert("1.0", initial["description"])

        ttk.Label(container, text="Putanja").grid(row=6, column=0, sticky="w", pady=(0, 6))
        path_row = ttk.Frame(container)
        path_row.grid(row=7, column=0, sticky="ew", pady=(0, 10))
        ttk.Entry(path_row, textvariable=self.path_var, width=31).pack(side="left", fill="x", expand=True)
        ttk.Button(path_row, text="Odaberi", command=self._pick_folder).pack(side="left", padx=(8, 0))

        actions = ttk.Frame(container)
        actions.grid(row=8, column=0, sticky="e", pady=(12, 0))
        ttk.Button(actions, text="Otkazi", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(actions, text="Sacuvaj", command=self._save).pack(side="right")

        container.columnconfigure(0, weight=1)
        self.transient(parent)
        self.grab_set()
        self.wait_visibility()
        self._center(parent)
        self.focus()

    def _center(self, parent):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (width // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (height // 2)
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")

    def _pick_folder(self):
        selected = filedialog.askdirectory(title="Odaberi folder")
        if selected:
            self.path_var.set(selected)

    def _save(self):
        category_name = self.category_var.get().strip()
        name = self.name_var.get().strip()
        description = self.desc_text.get("1.0", "end").strip()
        path = self.path_var.get().strip()

        if not category_name:
            messagebox.showwarning("Validacija", "Odaberi kategoriju.", parent=self)
            return
        if not name:
            messagebox.showwarning("Validacija", "Naziv foldera je obavezan.", parent=self)
            return
        if not path:
            messagebox.showwarning("Validacija", "Putanja je obavezna.", parent=self)
            return

        self.result = {
            "category_id": self.category_map[category_name],
            "name": name,
            "description": description,
            "path": path,
        }
        self.destroy()
