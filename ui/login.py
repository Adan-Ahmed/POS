from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

from models.user import User
from services.auth import authenticate
from ui.assets import load_photoimage


class LoginWindow:
    def __init__(self, on_success: Callable[[User], None]) -> None:
        self.on_success = on_success
        self.root = tk.Tk()
        self.root.title("Store POS Login")
        self.root.geometry("420x420")
        self.root.resizable(False, False)
        self.root.configure(bg="#f5f7fb")

        self.logo_image = load_photoimage("store_logo.ppm")
        self._apply_style()

        main = ttk.Frame(self.root, padding=24)
        main.pack(fill="both", expand=True)
        main.configure(style="Card.TFrame")

        header = ttk.Frame(main)
        header.pack(fill="x", pady=(0, 20))
        if self.logo_image is not None:
            logo = tk.Label(header, image=self.logo_image, bg="#ffffff")
            logo.image = self.logo_image
            logo.pack(anchor="w", pady=(0, 8))
        else:
            logo_box = tk.Frame(header, bg="#16a34a", padx=14, pady=12)
            logo_box.pack(anchor="w", pady=(0, 8))
            tk.Label(logo_box, text="RETAIL POS", bg="#16a34a", fg="#ffffff", font=("Segoe UI", 16, "bold")).pack()
        ttk.Label(header, text="Welcome Back", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(header, text="Sign in to access the sales floor", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 0))

        form = ttk.Frame(main)
        form.pack(fill="x")

        ttk.Label(form, text="Username", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 4))
        self.username_entry = ttk.Entry(form, width=32)
        self.username_entry.pack(fill="x", pady=(0, 12))

        ttk.Label(form, text="Password", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 4))
        self.password_entry = ttk.Entry(form, width=32, show="*")
        self.password_entry.pack(fill="x", pady=(0, 16))
        self.password_entry.bind("<Return>", lambda _event: self.login())

        ttk.Button(form, text="Sign In", command=self.login, style="Accent.TButton").pack(fill="x")

        footer = ttk.Frame(main)
        footer.pack(fill="x", pady=(16, 0))
        ttk.Label(footer, text="Default login: admin / admin123", font=("Segoe UI", 9), foreground="#6b7280").pack(anchor="center")

    def _apply_style(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Card.TFrame", background="#ffffff")
        style.configure("TLabel", background="#ffffff", foreground="#111827", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10, "bold"))
        style.configure("Accent.TButton", background="#16a34a", foreground="#ffffff", padding=8)
        style.map("Accent.TButton", background=[("active", "#15803d")], foreground=[("active", "#ffffff")])

    def login(self) -> None:
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("Validation Error", "Username and password are required.")
            return

        user = authenticate(username, password)
        if user is None:
            messagebox.showerror("Login Failed", "Invalid username or password.")
            return

        self.root.destroy()
        self.on_success(user)

    def run(self) -> None:
        self.root.mainloop()
