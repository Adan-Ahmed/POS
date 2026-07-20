from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from database.db import db


class InventoryWindow:
    def __init__(self, parent: tk.Tk) -> None:
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("Inventory Management")
        self.window.geometry("960x560")
        self.window.minsize(900, 500)
        self.window.configure(bg="#f5f7fb")
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)

        self._apply_style()
        self._build_ui()
        self.refresh()

    def _apply_style(self) -> None:
        style = ttk.Style(self.window)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Panel.TFrame", background="#ffffff")
        style.configure("TLabel", background="#ffffff", foreground="#111827", font=("Segoe UI", 10))
        style.configure("Accent.TButton", background="#16a34a", foreground="#ffffff", padding=8)
        style.map("Accent.TButton", background=[("active", "#15803d")], foreground=[("active", "#ffffff")])
        style.configure("Secondary.TButton", background="#e5e7eb", foreground="#111827", padding=8)
        style.map("Secondary.TButton", background=[("active", "#d1d5db")])

    def _build_ui(self) -> None:
        outer = ttk.Frame(self.window, padding=16)
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer)
        header.pack(fill="x", pady=(0, 12))
        ttk.Label(header, text="Inventory Management", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(header, text="Keep stock accurate and products ready for sale", font=("Segoe UI", 10), foreground="#6b7280").pack(anchor="w", pady=(4, 0))

        button_frame = ttk.Frame(outer)
        button_frame.pack(fill="x", pady=(0, 10))
        ttk.Button(button_frame, text="Refresh", command=self.refresh, style="Secondary.TButton").pack(side="left", padx=(0, 6))
        ttk.Button(button_frame, text="Add Product", command=self.add_product, style="Accent.TButton").pack(side="left", padx=(0, 6))
        ttk.Button(button_frame, text="Update Stock", command=self.update_stock, style="Secondary.TButton").pack(side="left", padx=(0, 6))
        ttk.Button(button_frame, text="Delete", command=self.delete_product, style="Secondary.TButton").pack(side="left", padx=(0, 6))
        ttk.Button(button_frame, text="Back", command=self.on_close, style="Secondary.TButton").pack(side="right")

        container = ttk.Frame(outer, padding=8)
        container.pack(fill="both", expand=True)
        container.configure(style="Panel.TFrame")

        columns = ("id", "name", "price", "stock", "barcode")
        self.tree = ttk.Treeview(container, columns=columns, show="headings", height=16)
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("price", text="Price")
        self.tree.heading("stock", text="Stock")
        self.tree.heading("barcode", text="Barcode")
        self.tree.column("id", width=70, anchor="center")
        self.tree.column("name", width=260)
        self.tree.column("price", width=100, anchor="e")
        self.tree.column("stock", width=100, anchor="center")
        self.tree.column("barcode", width=180)
        self.tree.pack(fill="both", expand=True)

    def refresh(self) -> None:
        for item_id in self.tree.get_children():
            self.tree.delete(item_id)

        cursor = db.cursor()
        cursor.execute("SELECT id, name, price, stock, barcode FROM products ORDER BY id")
        for row in cursor.fetchall():
            self.tree.insert("", tk.END, values=(row.id, row.name, f"{row.price:.2f}", row.stock, row.barcode))

    def add_product(self) -> None:
        name = simpledialog.askstring("Add Product", "Enter product name:", parent=self.window)
        if not name:
            return

        price = simpledialog.askfloat("Add Product", "Enter price:", parent=self.window, minvalue=0.0)
        if price is None:
            return

        stock = simpledialog.askinteger("Add Product", "Enter stock:", parent=self.window, minvalue=0)
        if stock is None:
            return

        barcode = simpledialog.askstring("Add Product", "Enter barcode (optional):", parent=self.window)

        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO products (name, price, stock, barcode) VALUES (?, ?, ?, ?)",
            (name.strip(), price, stock, (barcode or None)),
        )
        db.commit()
        self.refresh()
        messagebox.showinfo("Success", "Product added successfully.")

    def update_stock(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a product first.")
            return

        product_values = self.tree.item(selected[0], "values")
        product_id = int(product_values[0])

        new_stock = simpledialog.askinteger("Update Stock", "Enter new stock value:", parent=self.window, minvalue=0)
        if new_stock is None:
            return

        cursor = db.cursor()
        cursor.execute("UPDATE products SET stock = ? WHERE id = ?", (new_stock, product_id))
        db.commit()
        self.refresh()
        messagebox.showinfo("Updated", "Stock updated successfully.")

    def delete_product(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a product to delete.")
            return

        product_values = self.tree.item(selected[0], "values")
        product_id = int(product_values[0])
        product_name = str(product_values[1])

        confirmed = messagebox.askyesno("Confirm Delete", f"Delete product '{product_name}'?")
        if not confirmed:
            return

        cursor = db.cursor()
        cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        db.commit()
        self.refresh()
        messagebox.showinfo("Deleted", "Product deleted successfully.")

    def on_close(self) -> None:
        self.window.destroy()
        self.parent.deiconify()
