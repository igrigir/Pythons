import os
import sqlite3
from pathlib import Path
from tkinter import messagebox

from models.database import Database
from views.dialogs import CategoryDialog, FolderDialog
from views.main_view import MainView


class AppController:
    def __init__(self, db_path: Path):
        self.db = Database(db_path)
        self.view = MainView()
        self.selected_category_id = None
        self.selected_folder_id = None
        self.selected_folder_path = None
        self.search_text = ""

        self._bind_events()
        self.load_categories()

    def _bind_events(self):
        self.view.btn_add_category.configure(command=self.on_add_category)
        self.view.btn_add_folder.configure(command=self.on_add_folder)
        self.view.btn_edit_category.configure(command=self.on_edit_category)
        self.view.btn_hide_category.configure(command=self.on_hide_category)
        self.view.btn_open_folder.configure(command=self.open_selected_folder)
        self.view.btn_edit_folder.configure(command=self.on_edit_folder)
        self.view.btn_hide_folder.configure(command=self.on_hide_folder)
        self.view.btn_search.configure(command=self.on_search)
        self.view.search_entry.bind("<Return>", self.on_search)
        self.view.category_tree.bind("<<TreeviewSelect>>", self.on_category_selected)
        self.view.folder_tree.bind("<<TreeviewSelect>>", self.on_folder_selected)

    def run(self):
        self.view.mainloop()

    def load_categories(self):
        tree = self.view.category_tree
        for item in tree.get_children():
            tree.delete(item)

        previous_selected = self.selected_category_id
        for cat in self.db.get_categories(self.search_text):
            hidden_text = "Da" if cat["hidden"] == 1 else "Ne"
            tree.insert("", "end", iid=str(cat["id"]), values=(cat["name"], hidden_text))

        self.clear_folders()

        if previous_selected and tree.exists(str(previous_selected)):
            tree.selection_set(str(previous_selected))
            tree.focus(str(previous_selected))
            self.selected_category_id = previous_selected
            self.load_folders(self.selected_category_id)
        else:
            self.selected_category_id = None

    def clear_folders(self):
        tree = self.view.folder_tree
        for item in tree.get_children():
            tree.delete(item)
        self.selected_folder_id = None
        self.selected_folder_path = None

    def on_category_selected(self, _event=None):
        selected = self.view.category_tree.selection()
        if not selected:
            self.selected_category_id = None
            self.clear_folders()
            return

        self.selected_category_id = int(selected[0])
        self.load_folders(self.selected_category_id)

    def load_folders(self, category_id: int):
        self.clear_folders()
        for folder in self.db.get_folders_by_category(category_id, self.search_text):
            self.view.folder_tree.insert(
                "",
                "end",
                iid=str(folder["id"]),
                values=(folder["name"], folder["path"], folder["dateAdded"]),
            )

    def on_folder_selected(self, _event=None):
        selected = self.view.folder_tree.selection()
        if not selected:
            self.selected_folder_id = None
            self.selected_folder_path = None
            return

        values = self.view.folder_tree.item(selected[0], "values")
        self.selected_folder_id = int(selected[0])
        self.selected_folder_path = values[1]

    def open_selected_folder(self):
        if not self.selected_folder_path:
            messagebox.showinfo("Info", "Odaberi folder iz grida.")
            return
        if not os.path.isdir(self.selected_folder_path):
            messagebox.showerror("Greska", "Putanja ne postoji ili nije folder.")
            return
        os.startfile(self.selected_folder_path)

    def on_add_category(self):
        dialog = CategoryDialog(self.view, "Dodaj kategoriju")
        self.view.wait_window(dialog)
        if not dialog.result:
            return
        try:
            self.db.add_category(dialog.result["name"], dialog.result["description"], dialog.result["hidden"])
            self.load_categories()
        except sqlite3.IntegrityError:
            messagebox.showerror("Greska", "Kategorija sa tim nazivom vec postoji.")

    def on_edit_category(self):
        if not self.selected_category_id:
            messagebox.showinfo("Info", "Odaberi kategoriju.")
            return

        current = self.db.get_category(self.selected_category_id)
        if not current:
            return

        initial = {
            "name": current["name"],
            "description": current["description"] or "",
            "hidden": current["hidden"],
        }
        dialog = CategoryDialog(self.view, "Izmijeni kategoriju", initial=initial)
        self.view.wait_window(dialog)
        if not dialog.result:
            return

        try:
            self.db.update_category(self.selected_category_id, dialog.result["name"], dialog.result["description"], dialog.result["hidden"])
            self.load_categories()
        except sqlite3.IntegrityError:
            messagebox.showerror("Greska", "Kategorija sa tim nazivom vec postoji.")

    def on_hide_category(self):
        if not self.selected_category_id:
            messagebox.showinfo("Info", "Odaberi kategoriju.")
            return

        if not messagebox.askyesno("Potvrda", "Sakriti kategoriju?"):
            return

        self.db.hide_category(self.selected_category_id)
        self.selected_category_id = None
        self.load_categories()

    def on_add_folder(self):
        categories = self.db.get_categories()
        if not categories:
            messagebox.showwarning("Nedostaju kategorije", "Prvo dodaj kategoriju.")
            return

        initial = None
        if self.selected_category_id:
            initial = {
                "category_id": self.selected_category_id,
                "name": "",
                "description": "",
                "path": "",
            }
        dialog = FolderDialog(self.view, categories, "Dodaj folder", initial=initial)
        self.view.wait_window(dialog)
        if not dialog.result:
            return

        self.db.add_folder(dialog.result["category_id"], dialog.result["name"], dialog.result["description"], dialog.result["path"])
        if self.selected_category_id == dialog.result["category_id"]:
            self.load_folders(self.selected_category_id)

    def on_edit_folder(self):
        if not self.selected_folder_id:
            messagebox.showinfo("Info", "Odaberi folder.")
            return

        categories = self.db.get_categories()
        if not categories:
            return

        current = self.db.get_folder(self.selected_folder_id)
        if not current:
            return

        initial = {
            "category_id": current["categoryId"],
            "name": current["name"],
            "description": current["description"] or "",
            "path": current["path"],
        }
        dialog = FolderDialog(self.view, categories, "Izmijeni folder", initial=initial)
        self.view.wait_window(dialog)
        if not dialog.result:
            return

        self.db.update_folder(self.selected_folder_id, dialog.result["category_id"], dialog.result["name"], dialog.result["description"], dialog.result["path"])
        if self.selected_category_id:
            self.load_folders(self.selected_category_id)

    def on_hide_folder(self):
        if not self.selected_folder_id:
            messagebox.showinfo("Info", "Odaberi folder.")
            return

        if not messagebox.askyesno("Potvrda", "Sakriti folder u aplikaciji? (folder na disku ostaje)"):
            return

        self.db.hide_folder(self.selected_folder_id)
        if self.selected_category_id:
            self.load_folders(self.selected_category_id)

    def on_search(self, _event=None):
        self.search_text = self.view.search_var.get().strip()
        self.load_categories()
