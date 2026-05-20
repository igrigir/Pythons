# main.py
import sys
import os
import sqlite3
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QStackedWidget, QLineEdit, QTableWidget,
                             QTableWidgetItem, QMessageBox, QHeaderView, QGroupBox, QFormLayout,
                             QComboBox, QDoubleSpinBox, QSpinBox, QDateEdit, QTabWidget,
                             QTextEdit, QFrame, QSplitter, QToolBar, QAction, QStatusBar,
                             QDialog, QDialogButtonBox, QGridLayout)
from PyQt5.QtCore import Qt, QDate, QSize
from PyQt5.QtGui import QFont, QIcon, QPixmap, QColor, QPalette
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

# Database setup
DB_PATH = r"C:\Users\lu000702127\Desktop\PythonAplikacija\app_database.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Partner table
    cursor.execute('''CREATE TABLE IF NOT EXISTS partners
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      code TEXT UNIQUE NOT NULL,
                      name TEXT NOT NULL,
                      phone TEXT,
                      email TEXT,
                      address TEXT)''')

    # Article table
    cursor.execute('''CREATE TABLE IF NOT EXISTS articles
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      cipher TEXT NOT NULL,
                      name TEXT NOT NULL,
                      description TEXT,
                      dimensions TEXT,
                      modelNumber TEXT)''')

    # Invoice table
    cursor.execute('''CREATE TABLE IF NOT EXISTS invoices
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      invoice_number TEXT UNIQUE NOT NULL,
                      partner_id INTEGER NOT NULL,
                      invoice_date TEXT NOT NULL,
                      total_amount REAL DEFAULT 0,
                      FOREIGN KEY (partner_id) REFERENCES partners (id))''')

    # Invoice items table
    cursor.execute('''CREATE TABLE IF NOT EXISTS invoice_items
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      invoice_id INTEGER NOT NULL,
                      article_id INTEGER NOT NULL,
                      quantity INTEGER NOT NULL,
                      price REAL NOT NULL,
                      FOREIGN KEY (invoice_id) REFERENCES invoices (id),
                      FOREIGN KEY (article_id) REFERENCES articles (id))''')

    conn.commit()
    conn.close()

# Custom widgets
class ModernButton(QPushButton):
    def __init__(self, text, color="#3498db"):
        super().__init__(text)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {self.darken_color(color)};
            }}
            QPushButton:pressed {{
                background-color: {self.darken_color(color, 20)};
            }}
        """)

    def darken_color(self, color, percent=10):
        # Simple color darkening - converts hex to RGB, darkens, returns hex
        color = color.lstrip('#')
        r = int(color[0:2], 16)
        g = int(color[2:4], 16)
        b = int(color[4:6], 16)
        r = max(0, r - int(r * percent / 100))
        g = max(0, g - int(g * percent / 100))
        b = max(0, b - int(b * percent / 100))
        return f"#{r:02x}{g:02x}{b:02x}"

class SearchLineEdit(QLineEdit):
    def __init__(self, placeholder="Search..."):
        super().__init__()
        self.setPlaceholderText(placeholder)
        self.setStyleSheet("""
            QLineEdit {
                padding: 6px;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 1px solid #3498db;
            }
        """)

class DataTableWidget(QTableWidget):
    def __init__(self, headers):
        super().__init__()
        self.setColumnCount(len(headers))
        self.setHorizontalHeaderLabels(headers)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.setAlternatingRowColors(True)
        self.setStyleSheet("""
            QTableWidget {
                gridline-color: #ecf0f1;
                font-size: 12px;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QTableWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
        """)

class PartnersWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.current_id = None
        self.init_ui()
        self.load_data()

    def init_ui(self):
        layout = QVBoxLayout()

        # Search bar
        search_layout = QHBoxLayout()
        self.search_input = SearchLineEdit("Search by name or code...")
        self.search_input.textChanged.connect(self.load_data)
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)

        # Table
        self.table = DataTableWidget(["ID", "Code", "Name", "Phone", "Email", "Address"])
        self.table.itemClicked.connect(self.on_item_clicked)
        layout.addWidget(self.table)

        # Form group
        form_group = QGroupBox("Partner Details")
        form_layout = QGridLayout()

        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("e.g., 00001")
        self.name_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.email_input = QLineEdit()
        self.address_input = QLineEdit()

        form_layout.addWidget(QLabel("Code:"), 0, 0)
        form_layout.addWidget(self.code_input, 0, 1)
        form_layout.addWidget(QLabel("Name:"), 1, 0)
        form_layout.addWidget(self.name_input, 1, 1)
        form_layout.addWidget(QLabel("Phone:"), 2, 0)
        form_layout.addWidget(self.phone_input, 2, 1)
        form_layout.addWidget(QLabel("Email:"), 3, 0)
        form_layout.addWidget(self.email_input, 3, 1)
        form_layout.addWidget(QLabel("Address:"), 4, 0)
        form_layout.addWidget(self.address_input, 4, 1)

        form_group.setLayout(form_layout)
        layout.addWidget(form_group)

        # Buttons
        btn_layout = QHBoxLayout()
        self.add_btn = ModernButton("Add", "#2ecc71")
        self.update_btn = ModernButton("Update", "#f39c12")
        self.delete_btn = ModernButton("Delete", "#e74c3c")
        self.clear_btn = ModernButton("Clear", "#95a5a6")

        self.add_btn.clicked.connect(self.add_partner)
        self.update_btn.clicked.connect(self.update_partner)
        self.delete_btn.clicked.connect(self.delete_partner)
        self.clear_btn.clicked.connect(self.clear_form)

        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.update_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.clear_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def load_data(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        search_term = self.search_input.text()
        if search_term:
            cursor.execute("SELECT * FROM partners WHERE name LIKE ? OR code LIKE ?",
                          (f'%{search_term}%', f'%{search_term}%'))
        else:
            cursor.execute("SELECT * FROM partners")
        rows = cursor.fetchall()
        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, col in enumerate(row):
                self.table.setItem(i, j, QTableWidgetItem(str(col)))
        conn.close()

    def on_item_clicked(self, item):
        row = item.row()
        self.current_id = int(self.table.item(row, 0).text())
        self.code_input.setText(self.table.item(row, 1).text())
        self.name_input.setText(self.table.item(row, 2).text())
        self.phone_input.setText(self.table.item(row, 3).text())
        self.email_input.setText(self.table.item(row, 4).text())
        self.address_input.setText(self.table.item(row, 5).text())

    def add_partner(self):
        if not self.code_input.text() or not self.name_input.text():
            QMessageBox.warning(self, "Warning", "Code and Name are required!")
            return
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO partners (code, name, phone, email, address) VALUES (?,?,?,?,?)",
                          (self.code_input.text(), self.name_input.text(), self.phone_input.text(),
                           self.email_input.text(), self.address_input.text()))
            conn.commit()
            QMessageBox.information(self, "Success", "Partner added successfully!")
            self.clear_form()
            self.load_data()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Error", "Partner code already exists!")
        conn.close()

    def update_partner(self):
        if not self.current_id:
            QMessageBox.warning(self, "Warning", "Please select a partner to update!")
            return
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("UPDATE partners SET code=?, name=?, phone=?, email=?, address=? WHERE id=?",
                      (self.code_input.text(), self.name_input.text(), self.phone_input.text(),
                       self.email_input.text(), self.address_input.text(), self.current_id))
        conn.commit()
        conn.close()
        QMessageBox.information(self, "Success", "Partner updated successfully!")
        self.clear_form()
        self.load_data()

    def delete_partner(self):
        if not self.current_id:
            QMessageBox.warning(self, "Warning", "Please select a partner to delete!")
            return
        reply = QMessageBox.question(self, "Confirm", "Are you sure you want to delete this partner?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM partners WHERE id=?", (self.current_id,))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Success", "Partner deleted successfully!")
            self.clear_form()
            self.load_data()

    def clear_form(self):
        self.current_id = None
        self.code_input.clear()
        self.name_input.clear()
        self.phone_input.clear()
        self.email_input.clear()
        self.address_input.clear()

class ArticlesWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.current_id = None
        self.init_ui()
        self.load_data()

    def init_ui(self):
        layout = QVBoxLayout()

        # Search bar
        self.search_input = SearchLineEdit("Search by name or cipher...")
        self.search_input.textChanged.connect(self.load_data)
        layout.addWidget(self.search_input)

        # Table
        self.table = DataTableWidget(["ID", "Cipher", "Name", "Description", "Dimensions", "Model Number"])
        self.table.itemClicked.connect(self.on_item_clicked)
        layout.addWidget(self.table)

        # Form group
        form_group = QGroupBox("Article Details")
        form_layout = QGridLayout()

        self.cipher_input = QLineEdit()
        self.name_input = QLineEdit()
        self.desc_input = QLineEdit()
        self.dim_input = QLineEdit()
        self.model_input = QLineEdit()

        form_layout.addWidget(QLabel("Cipher:"), 0, 0)
        form_layout.addWidget(self.cipher_input, 0, 1)
        form_layout.addWidget(QLabel("Name:"), 1, 0)
        form_layout.addWidget(self.name_input, 1, 1)
        form_layout.addWidget(QLabel("Description:"), 2, 0)
        form_layout.addWidget(self.desc_input, 2, 1)
        form_layout.addWidget(QLabel("Dimensions:"), 3, 0)
        form_layout.addWidget(self.dim_input, 3, 1)
        form_layout.addWidget(QLabel("Model Number:"), 4, 0)
        form_layout.addWidget(self.model_input, 4, 1)

        form_group.setLayout(form_layout)
        layout.addWidget(form_group)

        # Buttons
        btn_layout = QHBoxLayout()
        self.add_btn = ModernButton("Add", "#2ecc71")
        self.update_btn = ModernButton("Update", "#f39c12")
        self.delete_btn = ModernButton("Delete", "#e74c3c")
        self.clear_btn = ModernButton("Clear", "#95a5a6")

        self.add_btn.clicked.connect(self.add_article)
        self.update_btn.clicked.connect(self.update_article)
        self.delete_btn.clicked.connect(self.delete_article)
        self.clear_btn.clicked.connect(self.clear_form)

        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.update_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.clear_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def load_data(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        search_term = self.search_input.text()
        if search_term:
            cursor.execute("SELECT * FROM articles WHERE name LIKE ? OR cipher LIKE ?",
                          (f'%{search_term}%', f'%{search_term}%'))
        else:
            cursor.execute("SELECT * FROM articles")
        rows = cursor.fetchall()
        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, col in enumerate(row):
                self.table.setItem(i, j, QTableWidgetItem(str(col)))
        conn.close()

    def on_item_clicked(self, item):
        row = item.row()
        self.current_id = int(self.table.item(row, 0).text())
        self.cipher_input.setText(self.table.item(row, 1).text())
        self.name_input.setText(self.table.item(row, 2).text())
        self.desc_input.setText(self.table.item(row, 3).text())
        self.dim_input.setText(self.table.item(row, 4).text())
        self.model_input.setText(self.table.item(row, 5).text())

    def add_article(self):
        if not self.cipher_input.text() or not self.name_input.text():
            QMessageBox.warning(self, "Warning", "Cipher and Name are required!")
            return
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO articles (cipher, name, description, dimensions, modelNumber) VALUES (?,?,?,?,?)",
                      (self.cipher_input.text(), self.name_input.text(), self.desc_input.text(),
                       self.dim_input.text(), self.model_input.text()))
        conn.commit()
        conn.close()
        QMessageBox.information(self, "Success", "Article added successfully!")
        self.clear_form()
        self.load_data()

    def update_article(self):
        if not self.current_id:
            QMessageBox.warning(self, "Warning", "Please select an article to update!")
            return
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("UPDATE articles SET cipher=?, name=?, description=?, dimensions=?, modelNumber=? WHERE id=?",
                      (self.cipher_input.text(), self.name_input.text(), self.desc_input.text(),
                       self.dim_input.text(), self.model_input.text(), self.current_id))
        conn.commit()
        conn.close()
        QMessageBox.information(self, "Success", "Article updated successfully!")
        self.clear_form()
        self.load_data()

    def delete_article(self):
        if not self.current_id:
            QMessageBox.warning(self, "Warning", "Please select an article to delete!")
            return
        reply = QMessageBox.question(self, "Confirm", "Are you sure you want to delete this article?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM articles WHERE id=?", (self.current_id,))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Success", "Article deleted successfully!")
            self.clear_form()
            self.load_data()

    def clear_form(self):
        self.current_id = None
        self.cipher_input.clear()
        self.name_input.clear()
        self.desc_input.clear()
        self.dim_input.clear()
        self.model_input.clear()

class InvoiceDialog(QDialog):
    def __init__(self, parent=None, invoice_id=None):
        super().__init__(parent)
        self.invoice_id = invoice_id
        self.setWindowTitle("Invoice" if not invoice_id else "Edit Invoice")
        self.setModal(True)
        self.resize(700, 500)
        self.init_ui()
        if invoice_id:
            self.load_invoice_data()

    def init_ui(self):
        layout = QVBoxLayout()

        # Invoice details
        details_group = QGroupBox("Invoice Details")
        details_layout = QFormLayout()

        self.invoice_number = QLineEdit()
        self.partner_combo = QComboBox()
        self.load_partners()
        self.invoice_date = QDateEdit()
        self.invoice_date.setDate(QDate.currentDate())
        self.invoice_date.setCalendarPopup(True)

        details_layout.addRow("Invoice Number:", self.invoice_number)
        details_layout.addRow("Partner:", self.partner_combo)
        details_layout.addRow("Date:", self.invoice_date)

        details_group.setLayout(details_layout)
        layout.addWidget(details_group)

        # Invoice items
        items_group = QGroupBox("Invoice Items")
        items_layout = QVBoxLayout()

        # Items table
        self.items_table = DataTableWidget(["Article", "Quantity", "Price", "Total"])
        self.items_table.setColumnCount(4)
        self.items_table.setHorizontalHeaderLabels(["Article", "Quantity", "Price", "Total"])
        items_layout.addWidget(self.items_table)

        # Add item form
        item_form_layout = QHBoxLayout()
        self.article_combo = QComboBox()
        self.load_articles()
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, 9999)
        self.price_spin = QDoubleSpinBox()
        self.price_spin.setRange(0, 999999)
        self.price_spin.setPrefix("$")
        add_item_btn = ModernButton("Add Item", "#3498db")
        add_item_btn.clicked.connect(self.add_item)

        item_form_layout.addWidget(QLabel("Article:"))
        item_form_layout.addWidget(self.article_combo)
        item_form_layout.addWidget(QLabel("Qty:"))
        item_form_layout.addWidget(self.quantity_spin)
        item_form_layout.addWidget(QLabel("Price:"))
        item_form_layout.addWidget(self.price_spin)
        item_form_layout.addWidget(add_item_btn)
        items_layout.addLayout(item_form_layout)

        items_group.setLayout(items_layout)
        layout.addWidget(items_group)

        # Total and buttons
        total_layout = QHBoxLayout()
        self.total_label = QLabel("Total: $0.00")
        self.total_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        total_layout.addWidget(self.total_label)
        total_layout.addStretch()

        btn_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btn_box.accepted.connect(self.save_invoice)
        btn_box.rejected.connect(self.reject)
        total_layout.addWidget(btn_box)

        layout.addLayout(total_layout)
        self.setLayout(layout)

        self.items = []  # Store items as dicts

    def load_partners(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM partners")
        for row in cursor.fetchall():
            self.partner_combo.addItem(f"{row[1]} (ID: {row[0]})", row[0])
        conn.close()

    def load_articles(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM articles")
        for row in cursor.fetchall():
            self.article_combo.addItem(row[1], row[0])
        conn.close()

    def add_item(self):
        article_id = self.article_combo.currentData()
        article_name = self.article_combo.currentText()
        quantity = self.quantity_spin.value()
        price = self.price_spin.value()
        total = quantity * price

        self.items.append({
            'article_id': article_id,
            'article_name': article_name,
            'quantity': quantity,
            'price': price,
            'total': total
        })
        self.refresh_items_table()
        self.update_total()

    def refresh_items_table(self):
        self.items_table.setRowCount(len(self.items))
        for i, item in enumerate(self.items):
            self.items_table.setItem(i, 0, QTableWidgetItem(item['article_name']))
            self.items_table.setItem(i, 1, QTableWidgetItem(str(item['quantity'])))
            self.items_table.setItem(i, 2, QTableWidgetItem(f"${item['price']:.2f}"))
            self.items_table.setItem(i, 3, QTableWidgetItem(f"${item['total']:.2f}"))

    def update_total(self):
        total = sum(item['total'] for item in self.items)
        self.total_label.setText(f"Total: ${total:.2f}")

    def save_invoice(self):
        if not self.invoice_number.text() or self.partner_combo.currentIndex() < 0:
            QMessageBox.warning(self, "Warning", "Invoice number and partner are required!")
            return

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        try:
            if self.invoice_id:
                # Update existing invoice
                cursor.execute("UPDATE invoices SET invoice_number=?, partner_id=?, invoice_date=?, total_amount=? WHERE id=?",
                              (self.invoice_number.text(), self.partner_combo.currentData(),
                               self.invoice_date.date().toString("yyyy-MM-dd"),
                               sum(item['total'] for item in self.items), self.invoice_id))
                # Delete old items
                cursor.execute("DELETE FROM invoice_items WHERE invoice_id=?", (self.invoice_id,))
            else:
                # Insert new invoice
                cursor.execute("INSERT INTO invoices (invoice_number, partner_id, invoice_date, total_amount) VALUES (?,?,?,?)",
                              (self.invoice_number.text(), self.partner_combo.currentData(),
                               self.invoice_date.date().toString("yyyy-MM-dd"),
                               sum(item['total'] for item in self.items)))
                self.invoice_id = cursor.lastrowid

            # Insert items
            for item in self.items:
                cursor.execute("INSERT INTO invoice_items (invoice_id, article_id, quantity, price) VALUES (?,?,?,?)",
                              (self.invoice_id, item['article_id'], item['quantity'], item['price']))

            conn.commit()
            QMessageBox.information(self, "Success", "Invoice saved successfully!")
            self.accept()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Error", "Invoice number already exists!")
        finally:
            conn.close()

    def load_invoice_data(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT invoice_number, partner_id, invoice_date FROM invoices WHERE id=?", (self.invoice_id,))
        invoice = cursor.fetchone()
        if invoice:
            self.invoice_number.setText(invoice[0])
            index = self.partner_combo.findData(invoice[1])
            if index >= 0:
                self.partner_combo.setCurrentIndex(index)
            self.invoice_date.setDate(QDate.fromString(invoice[2], "yyyy-MM-dd"))

            cursor.execute("SELECT article_id, quantity, price FROM invoice_items WHERE invoice_id=?", (self.invoice_id,))
            for row in cursor.fetchall():
                cursor.execute("SELECT name FROM articles WHERE id=?", (row[0],))
                article_name = cursor.fetchone()[0]
                self.items.append({
                    'article_id': row[0],
                    'article_name': article_name,
                    'quantity': row[1],
                    'price': row[2],
                    'total': row[1] * row[2]
                })
            self.refresh_items_table()
            self.update_total()
        conn.close()

class InvoicesWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_data()

    def init_ui(self):
        layout = QVBoxLayout()

        # Search bar
        search_layout = QHBoxLayout()
        self.search_input = SearchLineEdit("Search by invoice number...")
        self.search_input.textChanged.connect(self.load_data)
        search_layout.addWidget(self.search_input)

        # Buttons
        self.add_btn = ModernButton("New Invoice", "#2ecc71")
        self.add_btn.clicked.connect(self.new_invoice)
        search_layout.addWidget(self.add_btn)
        layout.addLayout(search_layout)

        # Table
        self.table = DataTableWidget(["ID", "Invoice Number", "Partner", "Date", "Total Amount"])
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Invoice Number", "Partner", "Date", "Total Amount"])
        self.table.itemDoubleClicked.connect(self.view_invoice)
        layout.addWidget(self.table)

        self.setLayout(layout)

    def load_data(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        search_term = self.search_input.text()
        query = """SELECT i.id, i.invoice_number, p.name, i.invoice_date, i.total_amount 
                   FROM invoices i JOIN partners p ON i.partner_id = p.id"""
        if search_term:
            query += " WHERE i.invoice_number LIKE ?"
            cursor.execute(query, (f'%{search_term}%',))
        else:
            cursor.execute(query)
        rows = cursor.fetchall()
        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(str(row[0])))
            self.table.setItem(i, 1, QTableWidgetItem(row[1]))
            self.table.setItem(i, 2, QTableWidgetItem(row[2]))
            self.table.setItem(i, 3, QTableWidgetItem(row[3]))
            self.table.setItem(i, 4, QTableWidgetItem(f"${row[4]:.2f}"))
        conn.close()

    def new_invoice(self):
        dialog = InvoiceDialog(self)
        if dialog.exec_():
            self.load_data()

    def view_invoice(self, item):
        row = item.row()
        invoice_id = int(self.table.item(row, 0).text())
        dialog = InvoiceDialog(self, invoice_id)
        if dialog.exec_():
            self.load_data()

class DashboardWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Stats cards
        stats_layout = QHBoxLayout()
        self.partner_count_label = self.create_stat_card("Total Partners", "0")
        self.article_count_label = self.create_stat_card("Total Articles", "0")
        self.invoice_count_label = self.create_stat_card("Total Invoices", "0")
        self.revenue_label = self.create_stat_card("Total Revenue", "$0")

        stats_layout.addWidget(self.partner_count_label)
        stats_layout.addWidget(self.article_count_label)
        stats_layout.addWidget(self.invoice_count_label)
        stats_layout.addWidget(self.revenue_label)
        layout.addLayout(stats_layout)

        # Chart
        self.figure = Figure(figsize=(8, 4), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)

        self.load_dashboard_data()
        self.setLayout(layout)

    def create_stat_card(self, title, value):
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        layout = QVBoxLayout()
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 14px; color: #7f8c8d;")
        value_label = QLabel(value)
        value_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        card.setLayout(layout)
        card.value_label = value_label
        return card

    def load_dashboard_data(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Get counts
        cursor.execute("SELECT COUNT(*) FROM partners")
        partner_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM articles")
        article_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM invoices")
        invoice_count = cursor.fetchone()[0]
        cursor.execute("SELECT SUM(total_amount) FROM invoices")
        total_revenue = cursor.fetchone()[0] or 0

        self.partner_count_label.value_label.setText(str(partner_count))
        self.article_count_label.value_label.setText(str(article_count))
        self.invoice_count_label.value_label.setText(str(invoice_count))
        self.revenue_label.value_label.setText(f"${total_revenue:.2f}")

        # Create chart - monthly revenue
        cursor.execute("SELECT strftime('%Y-%m', invoice_date) as month, SUM(total_amount) FROM invoices GROUP BY month ORDER BY month")
        data = cursor.fetchall()
        conn.close()

        self.figure.clear()
        ax = self.figure.add_subplot(111)
        if data:
            months = [row[0] for row in data]
            revenues = [row[1] for row in data]
            ax.bar(months, revenues, color='#3498db')
            ax.set_title('Monthly Revenue', fontsize=14, fontweight='bold')
            ax.set_xlabel('Month')
            ax.set_ylabel('Revenue ($)')
            ax.tick_params(axis='x', rotation=45)
        else:
            ax.text(0.5, 0.5, 'No data available', ha='center', va='center')
        self.canvas.draw()

class ModernCRUDApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Modern CRUD Application")
        self.setGeometry(100, 100, 1200, 700)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f6fa;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #dcdde1;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)

        # Main widget and layout
        main_widget = QWidget()
        main_layout = QHBoxLayout()
        main_widget.setLayout(main_layout)

        # Left sidebar
        sidebar = QWidget()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet("""
            QWidget {
                background-color: #2c3e50;
                border-radius: 10px;
            }
        """)
        sidebar_layout = QVBoxLayout()

        # User info at top left corner
        user_widget = QWidget()
        user_layout = QHBoxLayout()
        user_icon = QLabel()
        user_icon.setPixmap(QPixmap(40, 40))
        user_icon.setStyleSheet("background-color: #3498db; border-radius: 20px;")
        user_icon.setText("👤")
        user_icon.setAlignment(Qt.AlignCenter)
        user_icon.setFixedSize(40, 40)
        user_name = QLabel("Demo User")
        user_name.setStyleSheet("color: white; font-size: 14px; font-weight: bold;")
        user_layout.addWidget(user_icon)
        user_layout.addWidget(user_name)
        user_layout.addStretch()
        user_widget.setLayout(user_layout)
        sidebar_layout.addWidget(user_widget)
        sidebar_layout.addSpacing(30)

        # Navigation buttons
        self.nav_buttons = []
        nav_items = [
            ("📊 Dashboard", self.show_dashboard),
            ("🤝 Partners", self.show_partners),
            ("📦 Articles", self.show_articles),
            ("📄 Invoices", self.show_invoices)
        ]

        for text, slot in nav_items:
            btn = QPushButton(text)
            btn.setStyleSheet("""
                QPushButton {
                    text-align: left;
                    padding: 12px;
                    color: white;
                    font-size: 14px;
                    border: none;
                    border-radius: 5px;
                }
                QPushButton:hover {
                    background-color: #34495e;
                }
                QPushButton:checked {
                    background-color: #3498db;
                }
            """)
            btn.setCheckable(True)
            btn.clicked.connect(slot)
            self.nav_buttons.append(btn)
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()
        sidebar.setLayout(sidebar_layout)

        # Right content area
        self.content_stack = QStackedWidget()
        self.dashboard_widget = DashboardWidget()
        self.partners_widget = PartnersWidget()
        self.articles_widget = ArticlesWidget()
        self.invoices_widget = InvoicesWidget()

        self.content_stack.addWidget(self.dashboard_widget)
        self.content_stack.addWidget(self.partners_widget)
        self.content_stack.addWidget(self.articles_widget)
        self.content_stack.addWidget(self.invoices_widget)

        # Set default selection
        self.nav_buttons[0].setChecked(True)
        self.content_stack.setCurrentIndex(0)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.content_stack, 1)
        self.setCentralWidget(main_widget)

        # Status bar
        self.statusBar().showMessage("Ready")

    def show_dashboard(self):
        self.content_stack.setCurrentIndex(0)
        self.dashboard_widget.load_dashboard_data()
        self.update_nav_buttons(0)

    def show_partners(self):
        self.content_stack.setCurrentIndex(1)
        self.update_nav_buttons(1)

    def show_articles(self):
        self.content_stack.setCurrentIndex(2)
        self.update_nav_buttons(2)

    def show_invoices(self):
        self.content_stack.setCurrentIndex(3)
        self.update_nav_buttons(3)

    def update_nav_buttons(self, active_index):
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == active_index)

if __name__ == "__main__":
    # Create directory if not exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    init_db()
    app = QApplication(sys.argv)
    window = ModernCRUDApp()
    window.show()
    sys.exit(app.exec_())