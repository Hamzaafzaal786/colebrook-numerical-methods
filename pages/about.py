"""About page: equation, methods, credits."""

import tkinter as tk

from theme import COLORS, FONTS
from widgets import Card, ScrollFrame, flat_button


class AboutPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["surface"])
        self.app = app
        self._build()

    def _build(self):
        scroll = ScrollFrame(self, bg=COLORS["surface"])
        scroll.pack(fill="both", expand=True)
        body = scroll.body

        # hero banner
        hero = tk.Frame(body, bg=COLORS["bg"])
        hero.pack(fill="x")
        h_in = tk.Frame(hero, bg=COLORS["bg"])
        h_in.pack(fill="x", padx=48, pady=30)
        tk.Label(h_in, text="About this app", bg=COLORS["bg"], fg=COLORS["text_inv"],
                 font=("Segoe UI", 24, "bold"), anchor="w").pack(fill="x")
        tk.Label(h_in, text="A teaching tool for root-finding on a real engineering equation.",
                 bg=COLORS["bg"], fg=COLORS["muted_inv"], font=FONTS["body"],
                 anchor="w").pack(fill="x", pady=(4, 0))

        body_pad = tk.Frame(body, bg=COLORS["surface"])
        body_pad.pack(fill="both", expand=True, padx=36, pady=24)

        # equation card
        eq = Card(body_pad, title="Colebrook–White equation", accent=COLORS["primary"])
        eq.pack(fill="x", pady=(0, 16))
        tk.Label(eq.content, text="1/√f  =  −2 log₁₀( ε/(3.7D) + 2.51 / (Re√f) )",
                 bg=COLORS["surface"], fg=COLORS["primary"],
                 font=("Consolas", 14, "bold")).pack(anchor="w", pady=(0, 8))
        tk.Label(eq.content,
                 text="Set x = 1/√f. The residual solved by every method is\n"
                      "F(x) = x + 2 log₁₀( ε/(3.7D) + 2.51 x / Re ),  and  f = 1/x².",
                 bg=COLORS["surface"], fg=COLORS["text"], font=FONTS["body"],
                 justify="left", anchor="w").pack(fill="x")

        # methods card
        mcard = Card(body_pad, title="Methods implemented", accent=COLORS["accent"])
        mcard.pack(fill="x", pady=(0, 16))
        rows = [
            ("Bisection",       "Robust linear convergence, needs a sign-changing bracket."),
            ("False Position",  "Regula falsi — secant intercept inside a bracket."),
            ("Newton–Raphson",  "Quadratic local convergence; uses analytical or FD derivative."),
            ("Secant",          "Superlinear; no derivative needed."),
            ("Fixed-Point",     "x ← g(x) = −2 log₁₀(A + Bx); convergence if |g'| < 1."),
        ]
        for name, desc in rows:
            row = tk.Frame(mcard.content, bg=COLORS["surface"])
            row.pack(fill="x", pady=4)
            tk.Label(row, text=name, bg=COLORS["surface"], fg=COLORS["accent"],
                     font=FONTS["body_b"], width=18, anchor="w").pack(side="left")
            tk.Label(row, text=desc, bg=COLORS["surface"], fg=COLORS["text"],
                     font=FONTS["small"], anchor="w").pack(side="left", fill="x", expand=True)

        # shortcuts card
        kcard = Card(body_pad, title="Keyboard shortcuts", accent=COLORS["success"])
        kcard.pack(fill="x", pady=(0, 16))
        for k, d in [("F5 / Ctrl+Enter", "Run solver"),
                     ("Ctrl+R",          "Reset to defaults")]:
            row = tk.Frame(kcard.content, bg=COLORS["surface"])
            row.pack(fill="x", pady=2)
            tk.Label(row, text=k, bg=COLORS["surface_dim"], fg=COLORS["text"],
                     font=FONTS["mono_s"], padx=8, pady=2).pack(side="left")
            tk.Label(row, text="  " + d, bg=COLORS["surface"], fg=COLORS["text"],
                     font=FONTS["small"]).pack(side="left")

        # credits card
        ccard = Card(body_pad, title="Made by", accent=COLORS["pink"])
        ccard.pack(fill="x", pady=(0, 16))
        names = [
            "Syed Hamza Afzaal",
            "Mustafa",
            "Sufiyan Maqsood",
        ]
        for i, name in enumerate(names, start=1):
            row = tk.Frame(ccard.content, bg=COLORS["surface"])
            row.pack(fill="x", pady=3)
            tk.Label(row, text=f"{i}.", bg=COLORS["surface"], fg=COLORS["muted"],
                     font=FONTS["body_b"], width=3, anchor="w").pack(side="left")
            tk.Label(row, text=name, bg=COLORS["surface"], fg=COLORS["text"],
                     font=FONTS["body"], anchor="w").pack(side="left")

    def on_show(self):
        pass