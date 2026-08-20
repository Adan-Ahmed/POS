from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from models.user import User
from ui.customers import CustomersWindow
from ui.inventory import InventoryWindow
from ui.sales import SalesWindow
from ui.supplier import SuppliersWindow


class Dashboard:
    def __init__(self, user: User) -> None:
        self.user = user
        self.root = tk.Tk()
        self.root.title("Store POS Dashboard")
        self.root.geometry("780x560")
        self.root.minsize(720, 520)
        self.root.configure(bg="#f6f7fb")
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)

        self._apply_style()

        container = ttk.Frame(self.root, padding=24)
        container.pack(fill="both", expand=True)
        container.configure(style="Dashboard.TFrame")

        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))

        ttk.Label(header, text="Storefront POS", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        ttk.Label(header, text="Fast, clean, and reliable operations", font=("Segoe UI", 10), foreground="#6b7280").pack(anchor="w", pady=(4, 0))

        summary = ttk.Frame(container, padding=14)
        summary.pack(fill="x", pady=(0, 14))
        summary.configure(style="Panel.TFrame")
        ttk.Label(summary, text=f"Signed in as {self.user.username}", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        ttk.Label(summary, text=f"Role: {self.user.role.title()}", font=("Segoe UI", 10), foreground="#4b5563").pack(anchor="w", pady=(4, 0))

        buttons = ttk.Frame(container)
        buttons.pack(fill="both", expand=True)

        modules = [
            ("Sales", self.open_sales, "Process transactions"),
            ("Inventory", self.open_inventory, "Manage stock and products"),
            ("Customers", self.open_customers, "Manage customer records"),
            ("Suppliers", self.open_suppliers, "Manage vendor contacts"),
        ]

        for index, (title, command, subtitle) in enumerate(modules):
            card = ttk.Frame(buttons, padding=16)
            card.grid(row=index // 2, column=index % 2, padx=8, pady=8, sticky="nsew")
            card.configure(style="Card.TFrame")
            ttk.Label(card, text=title, font=("Segoe UI", 13, "bold")).pack(anchor="w")
            ttk.Label(card, text=subtitle, font=("Segoe UI", 10), foreground="#6b7280").pack(anchor="w", pady=(4, 12))
            ttk.Button(card, text=f"Open {title}", command=command, style="Accent.TButton").pack(anchor="w")

        buttons.columnconfigure(0, weight=1)
        buttons.columnconfigure(1, weight=1)
        buttons.rowconfigure(0, weight=1)
        buttons.rowconfigure(1, weight=1)

        footer = ttk.Frame(container)
        footer.pack(fill="x", pady=(16, 0))
        ttk.Button(footer, text="Exit", command=self.root.destroy, style="Secondary.TButton").pack(anchor="e")

    def _apply_style(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Dashboard.TFrame", background="#f6f7fb")
        style.configure("Panel.TFrame", background="#ffffff", relief="solid")
        style.configure("Card.TFrame", background="#ffffff", relief="solid")
        style.configure("TLabel", background="#f6f7fb", foreground="#111827", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10, "bold"))
        style.configure("Accent.TButton", background="#16a34a", foreground="#ffffff", padding=8)
        style.map("Accent.TButton", background=[("active", "#15803d")], foreground=[("active", "#ffffff")])
        style.configure("Secondary.TButton", background="#e5e7eb", foreground="#111827", padding=8)
        style.map("Secondary.TButton", background=[("active", "#d1d5db")])

    def open_sales(self) -> None:
        self.root.withdraw()
        SalesWindow(self.root, self.user)

    def open_inventory(self) -> None:
        self.root.withdraw()
        InventoryWindow(self.root)

    def open_customers(self) -> None:
        self.root.withdraw()
        CustomersWindow(self.root)

    def open_suppliers(self) -> None:
        self.root.withdraw()
        SuppliersWindow(self.root)

    def run(self) -> None:
        self.root.mainloop()
