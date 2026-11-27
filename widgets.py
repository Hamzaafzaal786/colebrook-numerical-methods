"""Reusable themed widgets: cards, stat chips, buttons, tables, scroll frames."""

import tkinter as tk
from tkinter import ttk

from theme import COLORS, FONTS


# ------------------------------------------------------------------ scroll
class ScrollFrame(tk.Frame):
    """A vertical-scrolling frame that resizes its content width."""

    def __init__(self, parent, bg=None, **kw):
        bg = bg or COLORS["surface"]
        super().__init__(parent, bg=bg, **kw)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical",
                                       command=self.canvas.yview)
        self.body = tk.Frame(self.canvas, bg=bg)
        self._win = self.canvas.create_window((0, 0), window=self.body, anchor="nw")

        self.body.bind("<Configure>",
                       lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>",
                         lambda e: self.canvas.itemconfig(self._win, width=e.width))
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.canvas.bind("<Enter>", lambda _e: self._bind_wheel(True))
        self.canvas.bind("<Leave>", lambda _e: self._bind_wheel(False))

    def _bind_wheel(self, on):
        if on:
            self.canvas.bind_all("<MouseWheel>", self._on_wheel)
            self.canvas.bind_all("<Button-4>", self._on_wheel)
            self.canvas.bind_all("<Button-5>", self._on_wheel)
        else:
            self.canvas.unbind_all("<MouseWheel>")
            self.canvas.unbind_all("<Button-4>")
            self.canvas.unbind_all("<Button-5>")

    def _on_wheel(self, event):
        if event.num == 4:
            delta = -1
        elif event.num == 5:
            delta = 1
        else:
            delta = int(-event.delta / 120)
        self.canvas.yview_scroll(delta, "units")


# ------------------------------------------------------------------ card
class Card(tk.Frame):
    """A bordered surface with optional title and accent bar."""

    def __init__(self, parent, title=None, accent=None, padx=14, pady=12, **kw):
        super().__init__(parent, bg=COLORS["border"], bd=0, **kw)
        self.accent = accent
        self.inner = tk.Frame(self, bg=COLORS["surface"])
        self.inner.pack(fill="both", expand=True, padx=1, pady=1)

        if title:
            head = tk.Frame(self.inner, bg=COLORS["surface"])
            head.pack(fill="x", padx=padx, pady=(pady, 6))
            if accent:
                bar = tk.Frame(head, bg=accent, width=4, height=18)
                bar.pack(side="left", padx=(0, 8))
                bar.pack_propagate(False)
            tk.Label(head, text=title, bg=COLORS["surface"], fg=COLORS["text"],
                     font=FONTS["h2"], anchor="w").pack(side="left")

        self.content = tk.Frame(self.inner, bg=COLORS["surface"])
        self.content.pack(fill="both", expand=True, padx=padx, pady=(0, pady))


# ------------------------------------------------------------------ stat chip
class StatChip(tk.Frame):
    """Big-number KPI tile."""

    def __init__(self, parent, label, value="—", unit="", accent=None):
        accent = accent or COLORS["primary"]
        super().__init__(parent, bg=COLORS["border"], bd=0)
        inner = tk.Frame(self, bg=COLORS["surface"])
        inner.pack(fill="both", expand=True, padx=1, pady=1)
        top = tk.Frame(inner, bg=COLORS["surface"])
        top.pack(fill="x", padx=12, pady=(10, 0))
        tk.Frame(top, bg=accent, width=6, height=6).pack(side="left", padx=(0, 6))
        tk.Label(top, text=label.upper(), bg=COLORS["surface"], fg=COLORS["muted"],
                 font=FONTS["tiny"]).pack(side="left")
        self.value_lbl = tk.Label(inner, text=value, bg=COLORS["surface"], fg=COLORS["text"],
                                  font=(FONTS["hero"][0], 20, "bold"), anchor="w")
        self.value_lbl.pack(fill="x", padx=12, pady=(2, 0))
        self.unit_lbl = tk.Label(inner, text=unit, bg=COLORS["surface"], fg=COLORS["muted"],
                                 font=FONTS["small"], anchor="w")
        self.unit_lbl.pack(fill="x", padx=12, pady=(0, 10))

    def set(self, value, unit=None):
        self.value_lbl.configure(text=value)
        if unit is not None:
            self.unit_lbl.configure(text=unit)


# ------------------------------------------------------------------ buttons
def flat_button(parent, text, command, kind="primary", **kw):
    """Colored flat button with hover."""
    palette = {
        "primary": (COLORS["primary"], COLORS["primary_dk"]),
        "success": (COLORS["success"], "#059669"),
        "warning": (COLORS["warning"], "#d97706"),
        "danger":  (COLORS["danger"],  "#dc2626"),
        "ghost":   (COLORS["surface_dim"], COLORS["border"]),
        "dark":    (COLORS["bg_alt"],  "#0b1425"),
    }
    base, hover = palette.get(kind, palette["primary"])
    fg = COLORS["text"] if kind == "ghost" else COLORS["text_inv"]
    btn = tk.Button(parent, text=text, command=command,
                    bg=base, fg=fg,
                    activebackground=hover, activeforeground=fg,
                    font=FONTS["body_b"], bd=0, padx=14, pady=kw.pop("pady", 8),
                    cursor="hand2", highlightthickness=0,
                    relief="flat", **kw)
    btn.bind("<Enter>", lambda _e: btn.configure(bg=hover))
    btn.bind("<Leave>", lambda _e: btn.configure(bg=base))
    return btn


# ------------------------------------------------------------------ labeled entry
class LabeledEntry(tk.Frame):
    def __init__(self, parent, label, var, hint=None, key=None, on_change=None):
        super().__init__(parent, bg=COLORS["surface"])
        tk.Label(self, text=label, bg=COLORS["surface"], fg=COLORS["text"],
                 font=FONTS["small"], anchor="w").pack(fill="x")
        self.entry = ttk.Entry(self, textvariable=var)
        self.entry.pack(fill="x", pady=(2, 0))
        if hint:
            tk.Label(self, text=hint, bg=COLORS["surface"], fg=COLORS["muted"],
                     font=FONTS["tiny"], anchor="w").pack(fill="x", pady=(2, 0))
        if on_change and key:
            self.entry.bind("<KeyRelease>", lambda _e: on_change(key))

    def set_valid(self, ok):
        self.entry.configure(style="TEntry" if ok else "EntryBad.TEntry")

        