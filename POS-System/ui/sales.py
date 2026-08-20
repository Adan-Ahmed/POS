from __future__ import annotations

import tkinter as tk
from decimal import Decimal
from tkinter import messagebox, ttk

from database.db import db
from models.product import Product
from models.user import User
from services.billing import BillingService


class CustomerDetailsDialog:
    def __init__(self, parent: tk.Tk) -> None:
        self.result: dict[str, str | None] | None = None
        self.window = tk.Toplevel(parent)
        self.window.title("Customer Details")
        self.window.geometry("420x320")
        self.window.transient(parent)
        self.window.grab_set()
        self.window.protocol("WM_DELETE_WINDOW", self.cancel)

        frame = ttk.Frame(self.window, padding=16)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Customer Details", font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 8))
        ttk.Label(frame, text="Enter customer details before completing the order.", foreground="#6b7280").pack(anchor="w", pady=(0, 12))

        self.name_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.address_var = tk.StringVar()

        ttk.Label(frame, text="Name").pack(anchor="w")
        ttk.Entry(frame, textvariable=self.name_var).pack(fill="x", pady=(0, 8))

        ttk.Label(frame, text="Phone").pack(anchor="w")
        ttk.Entry(frame, textvariable=self.phone_var).pack(fill="x", pady=(0, 8))

        ttk.Label(frame, text="Email").pack(anchor="w")
        ttk.Entry(frame, textvariable=self.email_var).pack(fill="x", pady=(0, 8))

        ttk.Label(frame, text="Address").pack(anchor="w")
        ttk.Entry(frame, textvariable=self.address_var).pack(fill="x", pady=(0, 8))

        buttons = ttk.Frame(frame)
        buttons.pack(fill="x", pady=(10, 0))
        ttk.Button(buttons, text="Continue", command=self.save, style="Accent.TButton").pack(side="left")
        ttk.Button(buttons, text="Skip", command=self.cancel, style="Secondary.TButton").pack(side="left", padx=(8, 0))

        self.window.bind("<Return>", lambda _event: self.save())
        self.window.wait_window()

    def save(self) -> None:
        name = self.name_var.get().strip()
        if not name:
            messagebox.showwarning("Required", "Customer name is required.", parent=self.window)
            return

        self.result = {
            "name": name,
            "phone": self.phone_var.get().strip() or None,
            "email": self.email_var.get().strip() or None,
            "address": self.address_var.get().strip() or None,
        }
        self.window.destroy()

    def cancel(self) -> None:
        self.result = None
        self.window.destroy()


class ReceiptWindow:
    def __init__(self, parent: tk.Tk, sale_id: int, customer_name: str, cashier_name: str, items: list, subtotal: Decimal, tax: Decimal, total: Decimal) -> None:
        self.window = tk.Toplevel(parent)
        self.window.title("Receipt")
        self.window.geometry("460x520")
        self.window.transient(parent)
        self.window.grab_set()

        frame = ttk.Frame(self.window, padding=16)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Receipt", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(frame, text="Thank you for your purchase", foreground="#6b7280").pack(anchor="w", pady=(4, 12))
        ttk.Label(frame, text=f"Sale ID: #{sale_id}", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        ttk.Label(frame, text=f"Customer: {customer_name}", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 0))
        ttk.Label(frame, text=f"Cashier: {cashier_name}", font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 0))

        separator = ttk.Separator(frame, orient="horizontal")
        separator.pack(fill="x", pady=(10, 10))

        for item in items:
            ttk.Label(frame, text=f"{item.name} x{item.qty}  ${item.price * item.qty:.2f}").pack(anchor="w")

        separator = ttk.Separator(frame, orient="horizontal")
        separator.pack(fill="x", pady=(10, 10))
        ttk.Label(frame, text=f"Subtotal: ${subtotal:.2f}", font=("Segoe UI", 10)).pack(anchor="w")
        ttk.Label(frame, text=f"Tax: ${tax:.2f}", font=("Segoe UI", 10)).pack(anchor="w")
        ttk.Label(frame, text=f"Total: ${total:.2f}", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(6, 0))

        ttk.Button(frame, text="Close", command=self.window.destroy, style="Accent.TButton").pack(anchor="e", pady=(16, 0))


class SalesWindow:
    def __init__(self, parent: tk.Tk, user: User) -> None:
        self.parent = parent
        self.user = user
        self.billing = BillingService()
        self.products: list[Product] = []
        self.customer_id: int | None = None
        self.customer_name = "Walk-in Customer"

        self.window = tk.Toplevel(parent)
        self.window.title("Sales Terminal")
        self.window.geometry("1120x720")
        self.window.minsize(1000, 680)
        self.window.configure(bg="#f5f7fb")
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)

        self._prompt_customer_details()
        self._apply_style()
        self._build_ui()
        self.refresh_products()
        self.refresh_cart()

    def _apply_style(self) -> None:
        style = ttk.Style(self.window)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Panel.TFrame", background="#ffffff")
        style.configure("TLabel", background="#ffffff", foreground="#111827", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10, "bold"))
        style.configure("Accent.TButton", background="#16a34a", foreground="#ffffff", padding=8)
        style.map("Accent.TButton", background=[("active", "#15803d")], foreground=[("active", "#ffffff")])
        style.configure("Secondary.TButton", background="#e5e7eb", foreground="#111827", padding=8)
        style.map("Secondary.TButton", background=[("active", "#d1d5db")])

    def _prompt_customer_details(self) -> None:
        dialog = CustomerDetailsDialog(self.window)
        if dialog.result is None:
            self.customer_name = "Walk-in Customer"
            self.customer_id = None
            return

        self.customer_id = self._create_or_get_customer(dialog.result)
        self.customer_name = str(dialog.result["name"])

    def _create_or_get_customer(self, details: dict[str, str | None]) -> int | None:
        name = str(details.get("name") or "").strip()
        phone = details.get("phone")
        email = details.get("email")
        address = details.get("address")

        cursor = db.cursor()
        if phone:
            cursor.execute(
                "SELECT TOP 1 id FROM customers WHERE LOWER(name) = LOWER(?) OR phone = ?",
                (name, phone),
            )
        else:
            cursor.execute("SELECT TOP 1 id FROM customers WHERE LOWER(name) = LOWER(?)", (name,))
        row = cursor.fetchone()
        if row is not None:
            return int(row.id)

        cursor.execute(
            "INSERT INTO customers (name, phone, email, address) OUTPUT INSERTED.id VALUES (?, ?, ?, ?)",
            (name, phone, email, address),
        )
        customer_id = int(cursor.fetchone()[0])
        db.commit()
        return customer_id

    def _build_ui(self) -> None:
        main = ttk.Frame(self.window, padding=16)
        main.pack(fill="both", expand=True)
        main.configure(style="Card.TFrame")

        header = ttk.Frame(main)
        header.pack(fill="x", pady=(0, 12))
        ttk.Label(header, text="Sales Terminal", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(header, text=f"Cashier: {self.user.username}   |   Customer: {self.customer_name}", font=("Segoe UI", 10), foreground="#6b7280").pack(anchor="w", pady=(4, 0))

        content = ttk.Frame(main)
        content.pack(fill="both", expand=True)

        left_panel = ttk.LabelFrame(content, text="Available Items", padding=12)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 12))
        left_panel.configure(style="Panel.TFrame")

        self.products_canvas = tk.Canvas(left_panel, highlightthickness=0, bg="#ffffff")
        scrollbar = ttk.Scrollbar(left_panel, orient="vertical", command=self.products_canvas.yview)
        self.products_frame = ttk.Frame(self.products_canvas)
        self.products_frame.bind(
            "<Configure>",
            lambda _e: self.products_canvas.configure(scrollregion=self.products_canvas.bbox("all")),
        )

        canvas_window = self.products_canvas.create_window((0, 0), window=self.products_frame, anchor="nw")
        self.products_canvas.bind(
            "<Configure>",
            lambda e: self.products_canvas.itemconfigure(canvas_window, width=e.width),
        )
        self.products_canvas.configure(yscrollcommand=scrollbar.set)
        self.products_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        right_panel = ttk.LabelFrame(content, text="Current Order", padding=12)
        right_panel.pack(side="right", fill="both", expand=True)
        right_panel.configure(style="Panel.TFrame")

        self.cart_listbox = tk.Listbox(right_panel, height=18, font=("Segoe UI", 10), bd=0, relief="flat", bg="#f9fafb")
        self.cart_listbox.pack(fill="both", expand=True, pady=(0, 8))

        controls = ttk.Frame(right_panel)
        controls.pack(fill="x", pady=(0, 8))
        ttk.Button(controls, text="Remove Selected", command=self.remove_selected, style="Secondary.TButton").pack(side="left", padx=(0, 6))
        ttk.Button(controls, text="Clear Cart", command=self.clear_cart, style="Secondary.TButton").pack(side="left")

        summary = ttk.Frame(right_panel)
        summary.pack(fill="x", pady=(8, 8))
        self.total_label = ttk.Label(summary, text="", anchor="w", font=("Segoe UI", 11, "bold"))
        self.total_label.pack(anchor="w")

        actions = ttk.Frame(right_panel)
        actions.pack(fill="x")
        ttk.Button(actions, text="Pay Now", command=self.pay_now, style="Accent.TButton").pack(side="left", fill="x", expand=True, padx=(0, 6))
        ttk.Button(actions, text="Back", command=self.on_close, style="Secondary.TButton").pack(side="right")

    def refresh_products(self) -> None:
        cursor = db.cursor()
        cursor.execute(
            """
            SELECT id, name, price, stock, barcode
            FROM products
            WHERE stock > 0
            ORDER BY name
            """
        )
        self.products = [Product.from_row(row) for row in cursor.fetchall()]

        for widget in self.products_frame.winfo_children():
            widget.destroy()

        for idx, product in enumerate(self.products):
            button = tk.Button(
                self.products_frame,
                text=f"{product.name}\n${Decimal(product.price):.2f} | Stock: {product.stock}",
                bg="#16a34a",
                fg="white",
                font=("Segoe UI", 10, "bold"),
                padx=10,
                pady=10,
                activebackground="#15803d",
                activeforeground="white",
                bd=0,
                relief="flat",
                command=lambda p=product: self.add_to_cart(p),
            )
            row = idx // 2
            col = idx % 2
            button.grid(row=row, column=col, sticky="nsew", padx=6, pady=6)

        self.products_frame.grid_columnconfigure(0, weight=1)
        self.products_frame.grid_columnconfigure(1, weight=1)

    def add_to_cart(self, product: Product) -> None:
        self.billing.add_item(product)
        self.refresh_cart()

    def remove_selected(self) -> None:
        selection = self.cart_listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item to remove.")
            return
        self.billing.remove_item(selection[0])
        self.refresh_cart()

    def clear_cart(self) -> None:
        self.billing.clear()
        self.refresh_cart()

    def refresh_cart(self) -> None:
        self.cart_listbox.delete(0, tk.END)
        for item in self.billing.cart:
            line_total = item.price * item.qty
            self.cart_listbox.insert(
                tk.END,
                f"{item.name} x{item.qty} @ ${item.price:.2f} = ${line_total:.2f}",
            )

        subtotal = self.billing.get_subtotal()
        tax = self.billing.get_tax()
        total = self.billing.get_total()
        self.total_label.config(text=f"Subtotal: ${subtotal:.2f}\nTax (8%): ${tax:.2f}\nTotal: ${total:.2f}")

    def pay_now(self) -> None:
        if not self.billing.cart:
            messagebox.showwarning("Empty Cart", "Add at least one item before checkout.")
            return

        subtotal = self.billing.get_subtotal()
        tax = self.billing.get_tax()
        total = self.billing.get_total()

        try:
            sale_id, receipt_items = self.billing.checkout(self.user.id, self.customer_id)
        except Exception as exc:
            messagebox.showerror("Checkout Failed", str(exc))
            return

        ReceiptWindow(
            self.window,
            sale_id,
            self.customer_name,
            self.user.username,
            receipt_items,
            subtotal,
            tax,
            total,
        )
        self.refresh_products()
        self.refresh_cart()

    def on_close(self) -> None:
        self.window.destroy()
        self.parent.deiconify()
