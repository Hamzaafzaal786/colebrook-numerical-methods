"""Centralized palette, typography, and ttk styling."""

import tkinter as tk
from tkinter import ttk

# ---------- palette ----------
COLORS = {
    "bg":           "#0f172a",   # deep slate (app background)
    "bg_alt":       "#111c33",
    "surface":      "#ffffff",
    "surface_alt":  "#f8fafc",
    "surface_dim":  "#eef2f7",
    "text":         "#0f172a",
    "text_inv":     "#e2e8f0",
    "muted":        "#64748b",
    "muted_inv":    "#94a3b8",
    "border":       "#e2e8f0",
    "border_dim":   "#cbd5e1",
    "primary":      "#0ea5e9",
    "primary_dk":   "#0284c7",
    "primary_bg":   "#e0f2fe",
    "accent":       "#8b5cf6",
    "accent_bg":    "#ede9fe",
    "success":      "#10b981",
    "success_bg":   "#d1fae5",
    "warning":      "#f59e0b",
    "warning_bg":   "#fef3c7",
    "danger":       "#ef4444",
    "danger_bg":    "#fee2e2",
    "pink":         "#ec4899",
}

METHOD_COLORS = {
    "Bisection":      "#0ea5e9",
    "False Position": "#8b5cf6",
    "Newton-Raphson": "#ec4899",
    "Secant":         "#f59e0b",
    "Fixed-Point":    "#10b981",
}

# ---------- typography ----------
FONT_FAMILY = "Segoe UI"
FONTS = {
    "hero":    (FONT_FAMILY, 26, "bold"),
    "h1":      (FONT_FAMILY, 18, "bold"),
    "h2":      (FONT_FAMILY, 14, "bold"),
    "h3":      (FONT_FAMILY, 11, "bold"),
    "body":    (FONT_FAMILY, 10),
    "body_b":  (FONT_FAMILY, 10, "bold"),
    "small":   (FONT_FAMILY, 9),
    "tiny":    (FONT_FAMILY, 8),
    "mono":    ("Consolas", 10),
    "mono_s":  ("Consolas", 9),
}


def apply_styles(root):
    """Configure ttk styles once for the whole app."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    # base
    style.configure(".", background=COLORS["surface"], foreground=COLORS["text"],
                    font=FONTS["body"])
    style.configure("TFrame", background=COLORS["surface"])
    style.configure("TLabel", background=COLORS["surface"], foreground=COLORS["text"])

    # entries
    style.configure("TEntry",
                    fieldbackground=COLORS["surface_alt"],
                    foreground=COLORS["text"],
                    bordercolor=COLORS["border_dim"],
                    lightcolor=COLORS["border_dim"],
                    darkcolor=COLORS["border_dim"],
                    padding=6)
    style.map("TEntry",
              bordercolor=[("focus", COLORS["primary"])],
              lightcolor=[("focus", COLORS["primary"])],
              darkcolor=[("focus", COLORS["primary"])])
    style.configure("EntryBad.TEntry",
                    fieldbackground=COLORS["danger_bg"],
                    bordercolor=COLORS["danger"],
                    lightcolor=COLORS["danger"],
                    darkcolor=COLORS["danger"])

    # combobox
    style.configure("TCombobox", padding=4,
                    fieldbackground=COLORS["surface_alt"],
                    background=COLORS["surface_alt"],
                    arrowcolor=COLORS["muted"])
    style.map("TCombobox",
              fieldbackground=[("readonly", COLORS["surface_alt"])],
              selectbackground=[("readonly", COLORS["primary_bg"])],
              selectforeground=[("readonly", COLORS["text"])])

    # checkbutton
    style.configure("TCheckbutton",
                    background=COLORS["surface"],
                    foreground=COLORS["text"],
                    font=FONTS["body"])
    style.map("TCheckbutton",
              background=[("active", COLORS["surface"])],
              indicatorcolor=[("selected", COLORS["primary"])])

    # notebooks (used sparingly)
    style.configure("TNotebook", background=COLORS["surface"], borderwidth=0)
    style.configure("TNotebook.Tab",
                    background=COLORS["surface_dim"],
                    foreground=COLORS["muted"],
                    padding=(14, 6),
                    font=FONTS["body_b"],
                    borderwidth=0)
    style.map("TNotebook.Tab",
              background=[("selected", COLORS["surface"])],
              foreground=[("selected", COLORS["primary"])])

    # treeview
    style.configure("Treeview",
                    background=COLORS["surface"],
                    fieldbackground=COLORS["surface"],
                    foreground=COLORS["text"],
                    rowheight=30,
                    borderwidth=0,
                    font=FONTS["body"])
    style.configure("Treeview.Heading",
                    background=COLORS["surface_dim"],
                    foreground=COLORS["text"],
                    font=FONTS["body_b"],
                    padding=(6, 8),
                    borderwidth=0,
                    relief="flat")
    style.map("Treeview.Heading", background=[("active", COLORS["primary_bg"])])
    style.map("Treeview", background=[("selected", COLORS["primary_bg"])],
              foreground=[("selected", COLORS["text"])])

    # scrollbar
    style.configure("TScrollbar",
                    background=COLORS["surface_dim"],
                    troughcolor=COLORS["surface"],
                    borderwidth=0,
                    arrowsize=12)
    style.map("TScrollbar", background=[("active", COLORS["border_dim"])])

    # separators
    style.configure("TSeparator", background=COLORS["border"])