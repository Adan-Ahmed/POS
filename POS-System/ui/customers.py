from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from database.db import db


class CustomersWindow:
    def __init__(self, parent: tk.Tk) -> None:
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("Customer Records")
        self.window.geometry("980x560")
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
        style.configure("Accent.TButton", background="#16a34a", foreground="#ffffff", padding=8)
        style.map("Accent.TButton", background=[("active", "#15803d")], foreground=[("active", "#ffffff")])
        style.configure("Secondary.TButton", background="#e5e7eb", foreground="#111827", padding=8)
        style.map("Secondary.TButton", background=[("active", "#d1d5db")])

    def _build_ui(self) -> None:
        outer = ttk.Frame(self.window, padding=16)
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer)
        header.pack(fill="x", pady=(0, 12))
        ttk.Label(header, text="Customer Records", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(header, text="Build stronger relationships with every visit", font=("Segoe UI", 10), foreground="#6b7280").pack(anchor="w", pady=(4, 0))

        button_frame = ttk.Frame(outer)
        button_frame.pack(fill="x", pady=(0, 10))
        ttk.Button(button_frame, text="Refresh", command=self.refresh, style="Secondary.TButton").pack(side="left", padx=(0, 6))
        ttk.Button(button_frame, text="Add Customer", command=self.add_customer, style="Accent.TButton").pack(side="left", padx=(0, 6))
        ttk.Button(button_frame, text="Update", command=self.update_customer, style="Secondary.TButton").pack(side="left", padx=(0, 6))
        ttk.Button(button_frame, text="Delete", command=self.delete_customer, style="Secondary.TButton").pack(side="left", padx=(0, 6))
        ttk.Button(button_frame, text="Back", command=self.on_close, style="Secondary.TButton").pack(side="right")

        container = ttk.Frame(outer, padding=8)
        container.pack(fill="both", expand=True)
        container.configure(style="Panel.TFrame")

        columns = ("id", "name", "phone", "email", "address")
        self.tree = ttk.Treeview(container, columns=columns, show="headings", height=16)
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("phone", text="Phone")
        self.tree.heading("email", text="Email")
        self.tree.heading("address", text="Address")
        self.tree.column("id", width=70, anchor="center")
        self.tree.column("name", width=180)
        self.tree.column("phone", width=120)
        self.tree.column("email", width=200)
        self.tree.column("address", width=260)
        self.tree.pack(fill="both", expand=True)

    def refresh(self) -> None:
        for item_id in self.tree.get_children():
            self.tree.delete(item_id)

        cursor = db.cursor()
        cursor.execute("SELECT id, name, phone, email, address FROM customers ORDER BY id DESC")
        for row in cursor.fetchall():
            self.tree.insert("", tk.END, values=(row.id, row.name, row.phone or "", row.email or "", row.address or ""))

    def add_customer(self) -> None:
        name = simpledialog.askstring("Add Customer", "Customer name:", parent=self.window)
        if not name or not name.strip():
            messagebox.showwarning("Validation Error", "Customer name is required.")
            return

        phone = simpledialog.askstring("Add Customer", "Phone (optional):", parent=self.window)
        email = simpledialog.askstring("Add Customer", "Email (optional):", parent=self.window)
        address = simpledialog.askstring("Add Customer", "Address (optional):", parent=self.window)

        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO customers (name, phone, email, address) VALUES (?, ?, ?, ?)",
            (name.strip(), (phone or None), (email or None), (address or None)),
        )
        db.commit()
        self.refresh()
        messagebox.showinfo("Success", "Customer added successfully.")

    def update_customer(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a customer first.")
            return

        values = self.tree.item(selected[0], "values")
        customer_id = int(values[0])

        name = simpledialog.askstring("Update Customer", "Customer name:", initialvalue=values[1], parent=self.window)
        if not name or not name.strip():
            messagebox.showwarning("Validation Error", "Customer name is required.")
            return

        phone = simpledialog.askstring("Update Customer", "Phone:", initialvalue=values[2], parent=self.window)
        email = simpledialog.askstring("Update Customer", "Email:", initialvalue=values[3], parent=self.window)
        address = simpledialog.askstring("Update Customer", "Address:", initialvalue=values[4], parent=self.window)

        cursor = db.cursor()
        cursor.execute(
            "UPDATE customers SET name = ?, phone = ?, email = ?, address = ? WHERE id = ?",
            (name.strip(), (phone or None), (email or None), (address or None), customer_id),
        )
        db.commit()
        self.refresh()
        messagebox.showinfo("Updated", "Customer updated successfully.")

    def delete_customer(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a customer first.")
            return

        values = self.tree.item(selected[0], "values")
        customer_id = int(values[0])
        customer_name = str(values[1])
        confirmed = messagebox.askyesno("Confirm Delete", f"Delete customer '{customer_name}'?")
        if not confirmed:
            return

        cursor = db.cursor()
        cursor.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
        db.commit()
        self.refresh()
        messagebox.showinfo("Deleted", "Customer deleted successfully.")

    def on_close(self) -> None:
        self.window.destroy()
        self.parent.deiconify()
