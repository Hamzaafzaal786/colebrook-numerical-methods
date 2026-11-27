"""Function page: plot F(x) and located roots."""

import tkinter as tk

import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg, NavigationToolbar2Tk)

from theme import COLORS, FONTS, METHOD_COLORS
from widgets import Card


class FunctionPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["surface"])
        self.app = app
        self._build()

    def _build(self):
        wrap = tk.Frame(self, bg=COLORS["surface"])
        wrap.pack(fill="both", expand=True, padx=20, pady=16)

        tk.Label(wrap, text="Colebrook residual F(x) and located roots",
                 bg=COLORS["surface"], fg=COLORS["text"],
                 font=FONTS["h1"], anchor="w").pack(fill="x")

        self.hint = tk.Label(wrap, text="", bg=COLORS["surface"], fg=COLORS["muted"],
                             font=FONTS["small"], anchor="w")
        self.hint.pack(fill="x", pady=(2, 12))

        card = Card(wrap, accent=COLORS["primary"])
        card.pack(fill="both", expand=True)

        self.fig = Figure(figsize=(8, 5), dpi=100, facecolor=COLORS["surface"])
        self.ax = self.fig.add_subplot(111)
        self._style_ax(self.ax)
        self.canvas = FigureCanvasTkAgg(self.fig, master=card.content)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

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
        p = self.app.problem
        self.ax.clear()
        self._style_ax(self.ax)

        lo = max(0.05, min(p.a, p.x0, p.x1) * 0.75)
        hi = max(p.b, p.x1, 20) * 1.1
        xs = np.linspace(lo, hi, 600)
        ys = []
        for x in xs:
            try:
                ys.append(p.F(float(x)))
            except ValueError:
                ys.append(np.nan)

        self.ax.plot(xs, ys, color=COLORS["primary"], linewidth=2.2, label="F(x)")
        self.ax.axhline(0, color=COLORS["muted"], linewidth=.8)

        offset = 0.0
        results = self.app.results
        if results:
            for name, r in results.items():
                if not np.isfinite(r["root"]):
                    continue
                self.ax.scatter([r["root"] + offset], [p.F(r["root"])],
                                s=90, zorder=5, color=METHOD_COLORS[name],
                                edgecolor=COLORS["text"], linewidth=.6,
                                label=f"{name} root", alpha=0.85)
                offset += 0.05
            self.hint.configure(text="Markers are slightly offset horizontally for visibility.")
        else:
            self.hint.configure(text="Run the solver to see located roots.")

        self.ax.set_xlabel("x = 1/√f", color=COLORS["muted"], fontsize=9)
        self.ax.set_ylabel("F(x)", color=COLORS["muted"], fontsize=9)
        leg = self.ax.legend(fontsize=8, frameon=True, facecolor=COLORS["surface"])
        for t in leg.get_texts():
            t.set_color(COLORS["text"])
        self.fig.tight_layout()
        self.canvas.draw()