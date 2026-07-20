from __future__ import annotations

from pathlib import Path
import tkinter as tk


ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


def load_photoimage(name: str) -> tk.PhotoImage | None:
    path = ASSETS_DIR / name
    if not path.exists():
        return None

    try:
        return tk.PhotoImage(file=str(path))
    except (FileNotFoundError, tk.TclError, ValueError):
        return None
