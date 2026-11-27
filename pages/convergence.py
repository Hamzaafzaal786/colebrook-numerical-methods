"""Convergence page: semi-log residual decay per method."""

import tkinter as tk
from tkinter import ttk

import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg, NavigationToolbar2Tk)

from theme import COLORS, FONTS, METHOD_COLORS
from widgets import Card


class ConvergencePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["surface"])
        self.app = app
        self._build()

    def _build(self):
        wrap = tk.Frame(self, bg=COLORS["surface"])
        wrap.pack(fill="both", expand=True, padx=20, pady=16)

        tk.Label(wrap, text="Residual decay |F(xₙ)| per iteration (log scale)",
                 bg=COLORS["surface"], fg=COLORS["text"],
                 font=FONTS["h1"], anchor="w").pack(fill="x")

        self.hint = tk.Label(wrap, text="", bg=COLORS["surface"], fg=COLORS["muted"],
                             font=FONTS["small"], anchor="w")
        self.hint.pack(fill="x", pady=(2, 12))

        card = Card(wrap, accent=COLORS["accent"])
        card.pack(fill="both", expand=True)

        self.fig = Figure(figsize=(8, 5), dpi=100, facecolor=COLORS["surface"])
        self.ax = self.fig.add_subplot(111)
        self._style_ax(self.ax)
        self.canvas = FigureCanvasTkAgg(self.fig, master=card.content)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # toolbar
        tb_frame = tk.Frame(card.content, bg=COLORS["surface"])
        tb_frame.pack(fill="x")
        NavigationToolbar2Tk(self.canvas, tb_frame).update()

    def _style_ax(self, ax):
        ax.set_facecolor(COLORS["surface"])
        ax.tick_params(colors=COLORS["muted"], labelsize=9)
        for sp in ax.spines.values():
            sp.set_color(COLORS["border"])
        ax.grid(True, which="both", color=COLORS["border"], alpha=.5, linewidth=.6)

    def on_show(self):
        self.ax.clear()
        self._style_ax(self.ax)
        results = self.app.results
        if not results:
            self.hint.configure(text="Run the solver first — no results yet.")
            self.canvas.draw()
            return
        self.hint.configure(text="Hover, zoom and pan using the toolbar below.")
        any_hist = False
        for name, r in results.items():
            if not r["history"]:
                continue
            any_hist = True
            xs = [v[0] for v in r["history"]]
            ys = [max(abs(v[2]), 1e-16) for v in r["history"]]
            self.ax.semilogy(xs, ys, marker="o", markersize=4, linewidth=1.8,
                             color=METHOD_COLORS[name], label=name)
        self.ax.set_xlabel("Iteration n", color=COLORS["muted"], fontsize=9)
        self.ax.set_ylabel("|F(xₙ)|", color=COLORS["muted"], fontsize=9)
        if any_hist:
            leg = self.ax.legend(fontsize=8, frameon=True,
                                 facecolor=COLORS["surface"])
            for t in leg.get_texts():
                t.set_color(COLORS["text"])
        self.fig.tight_layout()
        self.canvas.draw()