import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox


class ArticlesViewMixin:
    def show_articles(self):
        self.clear_content()
        self.selected_article_id = None
        self.page_title("Articles", "Manage article catalog")
        card = self.create_card(self.content)
        self.create_articles_form(card)
        self.create_articles_grid(card)
        self.load_articles()

    def create_articles_form(self, parent):
        c = self.colors()
        form = tk.Frame(parent, bg=c["card"])
        form.pack(fill="x", padx=20, pady=16)
        self.article_search = self.input_with_label(form, "Search", 0, 0)
        ttk.Button(form, text="Search", command=self.load_articles).grid(row=1, column=2, padx=8)
        ttk.Button(form, text="Export Excel/CSV", command=lambda: self.export_tree_to_csv(self.articles_tree, "articles.csv")).grid(row=1, column=3, padx=8)
        ttk.Button(form, text="Clear", command=self.clear_article_form).grid(row=1, column=4, padx=8)
        self.article_cipher = self.input_with_label(form, "Cipher", 2, 0)
        self.article_name = self.input_with_label(form, "Name", 2, 1)
        self.article_description = self.input_with_label(form, "Description", 2, 2)
        self.article_dimensions = self.input_with_label(form, "Dimensions", 2, 3)
        self.article_model_number = self.input_with_label(form, "Model Number", 2, 4)
        btns = tk.Frame(form, bg=c["card"])
        btns.grid(row=4, column=0, columnspan=5, sticky="w", pady=(12, 0))
        ttk.Button(btns, text="Add", command=self.add_article).pack(side="left", padx=(0, 8))
        ttk.Button(btns, text="Update", command=self.update_article).pack(side="left", padx=8)
        ttk.Button(btns, text="Delete", command=self.delete_article).pack(side="left", padx=8)

    def create_articles_grid(self, parent):
        columns = ("id", "cipher", "name", "description", "dimensions", "model_number")
        self.articles_tree = ttk.Treeview(parent, columns=columns, show="headings")
        for col in columns:
            self.articles_tree.heading(col, text=col.upper())
        self.articles_tree.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.articles_tree.bind("<<TreeviewSelect>>", self.on_article_select)

    def load_articles(self):
        for item in self.articles_tree.get_children():
            self.articles_tree.delete(item)
        search = self.article_search.get().strip() if hasattr(self, "article_search") else ""
        rows = self.article_service.list_articles(search)
        for row in rows:
            self.articles_tree.insert("", "end", values=(row["id"], row["cipher"], row["name"], row["description"], row["dimensions"], row["model_number"]))

    def add_article(self):
        if not self.article_cipher.get().strip() or not self.article_name.get().strip():
            messagebox.showwarning("Validation", "Cipher and name are required.")
            return
        try:
            self.article_service.add_article(
                self.article_cipher.get(),
                self.article_name.get(),
                self.article_description.get(),
                self.article_dimensions.get(),
                self.article_model_number.get(),
            )
            self.clear_article_form()
            self.load_articles()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Article cipher already exists.")

    def update_article(self):
        if not self.selected_article_id:
            messagebox.showwarning("Selection", "Select an article first.")
            return
        self.article_service.update_article(
            self.selected_article_id,
            self.article_cipher.get(),
            self.article_name.get(),
            self.article_description.get(),
            self.article_dimensions.get(),
            self.article_model_number.get(),
        )
        self.clear_article_form()
        self.load_articles()

    def delete_article(self):
        if not self.selected_article_id:
            messagebox.showwarning("Selection", "Select an article first.")
            return
        if messagebox.askyesno("Delete", "Delete selected article?"):
            self.article_service.delete_article(self.selected_article_id)
            self.clear_article_form()
            self.load_articles()

    def on_article_select(self, event):
        selected = self.articles_tree.focus()
        if not selected:
            return
        values = self.articles_tree.item(selected, "values")
        self.selected_article_id = values[0]
        for entry, value in zip([self.article_cipher, self.article_name, self.article_description, self.article_dimensions, self.article_model_number], values[1:]):
            self.set_entry(entry, value)

    def clear_article_form(self):
        self.selected_article_id = None
        for entry in [self.article_search, self.article_cipher, self.article_name, self.article_description, self.article_dimensions, self.article_model_number]:
            self.set_entry(entry, "")
