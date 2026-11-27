"""Iterations page: full history table with method selector."""

import tkinter as tk
from tkinter import ttk

from theme import COLORS, FONTS, METHOD_COLORS
from widgets import Card


class IterationsPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["surface"])
        self.app = app
        self.selected = tk.StringVar(value="Bisection")
        self._build()

    def _build(self):
        wrap = tk.Frame(self, bg=COLORS["surface"])
        wrap.pack(fill="both", expand=True, padx=20, pady=16)

        head = tk.Frame(wrap, bg=COLORS["surface"])
        head.pack(fill="x", pady=(0, 12))
        tk.Label(head, text="Iteration detail", bg=COLORS["surface"], fg=COLORS["text"],
                 font=FONTS["h1"]).pack(side="left")
        tk.Label(head, text="Method:", bg=COLORS["surface"], fg=COLORS["muted"],
                 font=FONTS["body"]).pack(side="left", padx=(20, 6))
        self.combo = ttk.Combobox(head, textvariable=self.selected,
                                  state="readonly", width=20,
                                  values=list(METHOD_COLORS.keys()))
        self.combo.pack(side="left")
        self.combo.bind("<<ComboboxSelected>>", lambda _e: self._refresh())

        self.error_lbl = tk.Label(wrap, text="", bg=COLORS["danger_bg"],
                                  fg=COLORS["danger"], font=FONTS["body_b"],
                                  anchor="w", padx=10, pady=6)
        # pack only on error

        card = Card(wrap, accent=COLORS["warning"])
        card.pack(fill="both", expand=True)

        cols = ("n", "x", "fx", "err")
        self.tree = ttk.Treeview(card.content, columns=cols, show="headings")
        for c, h, w in (("n", "Iteration", 80),
                        ("x", "xₙ", 160),
                        ("fx", "F(xₙ)", 160),
                        ("err", "|Δxₙ|", 160)):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor="center", stretch=True)
        sb = ttk.Scrollbar(card.content, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def _refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        results = self.app.results
        name = self.selected.get()
        r = results.get(name) if results else None

        if r and not r["converged"] and r["message"]:
            self.error_lbl.configure(text=f"⚠  {r['message']}")
            self.error_lbl.pack(fill="x", pady=(0, 8), before=self.tree.master.master)
        else:
            self.error_lbl.pack_forget()

        if not r:
            return
        for n, x, fx, err in r["history"]:
            self.tree.insert("", "end", values=(n, f"{x:.10g}",
                                                f"{fx:.4e}", f"{err:.4e}"))

    def on_show(self):
        self._refresh()