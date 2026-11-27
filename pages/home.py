"""Landing page: hero, quick-start, feature cards, live friction preview."""

import tkinter as tk

from theme import COLORS, FONTS
from widgets import Card, StatChip, flat_button, ScrollFrame


class HomePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["surface"])
        self.app = app
        self._build()

    def _build(self):
        scroll = ScrollFrame(self, bg=COLORS["surface"])
        scroll.pack(fill="both", expand=True)
        body = scroll.body

        # ---- HERO ----
        hero = tk.Frame(body, bg=COLORS["bg"])
        hero.pack(fill="x")

        hero_inner = tk.Frame(hero, bg=COLORS["bg"])
        hero_inner.pack(fill="x", padx=48, pady=40)

        tk.Label(hero_inner, text="Colebrook Equation Solver",
                 bg=COLORS["bg"], fg=COLORS["text_inv"],
                 font=("Segoe UI", 32, "bold"), anchor="w").pack(fill="x")
        tk.Label(hero_inner,
                 text="Compare five classic root-finding methods on the "
                      "Colebrook–White friction factor equation.",
                 bg=COLORS["bg"], fg=COLORS["muted_inv"],
                 font=(FONTS["body"][0], 12), anchor="w").pack(fill="x", pady=(6, 0))

        tk.Label(hero_inner,
                 text="1/√f  =  −2 log₁₀( ε/(3.7D) + 2.51/(Re√f) )",
                 bg=COLORS["bg"], fg=COLORS["primary"],
                 font=("Consolas", 14, "bold"), anchor="w").pack(fill="x", pady=(14, 0))

        btn_row = tk.Frame(hero_inner, bg=COLORS["bg"])
        btn_row.pack(fill="x", pady=(22, 0))
        flat_button(btn_row, "▶  Open Solver", kind="primary",
                    command=lambda: self.app._show("solver")).pack(side="left")
        flat_button(btn_row, "ℹ  Learn the Methods", kind="ghost",
                    command=lambda: self.app._show("about")
                    ).pack(side="left", padx=8)

        # ---- LIVE STATS ----
        stats = tk.Frame(body, bg=COLORS["surface"])
        stats.pack(fill="x", padx=36, pady=(28, 0))

        self.chip_f  = StatChip(stats, "Friction factor f", "—", "Darcy–Weisbach", COLORS["primary"])
        self.chip_x  = StatChip(stats, "Root x = 1/√f",    "—", "dimensionless",   COLORS["accent"])
        self.chip_re = StatChip(stats, "Reynolds number",  "—", "user input",      COLORS["success"])
        self.chip_best = StatChip(stats, "Best method",    "—", "lowest |F(root)|", COLORS["warning"])

        for i, c in enumerate((self.chip_f, self.chip_x, self.chip_re, self.chip_best)):
            c.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 12, 0))
            stats.grid_columnconfigure(i, weight=1, uniform="stat")

        # ---- FEATURES ----
        feats = tk.Frame(body, bg=COLORS["surface"])
        feats.pack(fill="x", padx=36, pady=(28, 36))
        tk.Label(feats, text="What's inside", bg=COLORS["surface"], fg=COLORS["text"],
                 font=FONTS["h1"], anchor="w").pack(fill="x", pady=(0, 12))

        cards = tk.Frame(feats, bg=COLORS["surface"])
        cards.pack(fill="x")

        data = [
            ("🎯", "Five Methods", "Bisection, False Position, Newton–Raphson, "
                                  "Secant, and Fixed-Point — all from scratch.",
             COLORS["primary"]),
            ("📊", "Visual Comparison", "Residual decay plots, function graphs, "
                                       "and per-iteration tables.",
             COLORS["accent"]),
            ("⚡", "Live Feedback", "Instant validation, error indicators, and "
                                  "empirical convergence-order estimates.",
             COLORS["warning"]),
            ("🔬", "Engineering Ready", "Real Colebrook–White physics with "
                                       "analytical derivative support.",
             COLORS["success"]),
        ]
        for i, (icon, title, desc, accent) in enumerate(data):
            card = Card(cards, accent=accent)
            card.grid(row=i // 2, column=i % 2, sticky="nsew",
                      padx=(0, 12), pady=(0, 12))
            row = tk.Frame(card.content, bg=COLORS["surface"])
            row.pack(fill="x")
            tk.Label(row, text=icon, bg=COLORS["surface"], fg=accent,
                     font=("Segoe UI", 22)).pack(side="left", padx=(0, 10))
            col = tk.Frame(row, bg=COLORS["surface"])
            col.pack(side="left", fill="x", expand=True)
            tk.Label(col, text=title, bg=COLORS["surface"], fg=COLORS["text"],
                     font=FONTS["h3"], anchor="w").pack(fill="x")
            tk.Label(col, text=desc, bg=COLORS["surface"], fg=COLORS["muted"],
                     font=FONTS["small"], anchor="w", justify="left",
                     wraplength=340).pack(fill="x")
        cards.grid_columnconfigure(0, weight=1, uniform="feat")
        cards.grid_columnconfigure(1, weight=1, uniform="feat")

    def on_show(self):
        p = self.app.problem
        self.chip_re.set(f"{p.reynolds:,.0f}")
        if self.app.results:
            best = p.best(self.app.results)
            if best:
                name, r = best
                f = p.friction_factor(r["root"])
                self.chip_f.set(f"{f:.6f}")
                self.chip_x.set(f"{r['root']:.6f}")
                self.chip_best.set(name)
                return
        self.chip_f.set("—")
        self.chip_x.set("—")
        self.chip_best.set("—")