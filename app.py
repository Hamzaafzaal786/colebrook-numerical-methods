"""Application shell: window, sidebar navigation, page router, status bar."""

import tkinter as tk

from theme import COLORS, FONTS, apply_styles
from state import Problem

from pages.home         import HomePage
from pages.solver       import SolverPage
from pages.convergence  import ConvergencePage
from pages.function     import FunctionPage
from pages.iterations   import IterationsPage
from pages.about        import AboutPage


NAV = [
    ("home",        "🏠", "Home",         HomePage),
    ("solver",      "🧮", "Solver",       SolverPage),
    ("convergence", "📉", "Convergence",  ConvergencePage),
    ("function",    "📈", "Function",     FunctionPage),
    ("iterations",  "🔍", "Iterations",   IterationsPage),
    ("about",       "ℹ️", "About",        AboutPage),
]

PAGE_SUBTITLES = {
    "home":        "Overview and quick start",
    "solver":      "Configure inputs and compare methods",
    "convergence": "Residual decay per iteration",
    "function":    "Colebrook residual and located roots",
    "iterations":  "Full iteration history",
    "about":       "Equation, methods, credits",
}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Colebrook Numerical Methods — Comparator")
        self.geometry("1360x820")
        self.minsize(1120, 700)
        self.configure(bg=COLORS["bg"])
        apply_styles(self)

        # shared state
        self.problem = Problem()
        self.results = {}
        self.current_page = None
        self._pages = {}
        self._nav_buttons = {}

        self._build_layout()
        self._bind_shortcuts()
        self._show("home")

    # ================================================================ layout
    def _build_layout(self):
        # ----- sidebar -----
        self.sidebar = tk.Frame(self, bg=COLORS["bg"], width=210)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self._build_sidebar()

        # ----- main area -----
        main = tk.Frame(self, bg=COLORS["surface"])
        main.pack(side="left", fill="both", expand=True)

        # ----- header (navy, matches sidebar) -----
        header = tk.Frame(main, bg=COLORS["bg"], height=58)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Frame(header, bg=COLORS["bg_alt"], height=1).pack(side="bottom", fill="x")

        self.header_title = tk.Label(header, text="", bg=COLORS["bg"],
                                     fg=COLORS["text_inv"], font=FONTS["h1"])
        self.header_title.pack(side="left", padx=24, pady=14)
        self.header_sub = tk.Label(header, text="", bg=COLORS["bg"],
                                   fg=COLORS["muted_inv"], font=FONTS["small"])
        self.header_sub.pack(side="left", pady=18)

        # ----- status bar (packed before page container so it stays at bottom) -----
        self._status_bar = tk.Frame(main, bg=COLORS["primary"], height=30)
        self._status_bar.pack(fill="x", side="bottom")
        self._status_bar.pack_propagate(False)
        self.status_var = tk.StringVar(value="Ready. Configure the problem and press Solve.")
        self._status_label = tk.Label(self._status_bar, textvariable=self.status_var,
                                      bg=COLORS["primary"], fg=COLORS["text_inv"],
                                      font=FONTS["small"], anchor="w", padx=14)
        self._status_label.pack(fill="both", expand=True)

        # ----- page container -----
        self.page_container = tk.Frame(main, bg=COLORS["surface"])
        self.page_container.pack(fill="both", expand=True)

    def _build_sidebar(self):
        brand = tk.Frame(self.sidebar, bg=COLORS["bg"])
        brand.pack(fill="x", padx=20, pady=(22, 18))
        tk.Label(brand, text="⚙️", bg=COLORS["bg"], fg=COLORS["primary"],
                 font=("Segoe UI", 22, "bold")).pack(side="left")
        col = tk.Frame(brand, bg=COLORS["bg"])
        col.pack(side="left", padx=(8, 0))
        tk.Label(col, text="Colebrook", bg=COLORS["bg"], fg=COLORS["text_inv"],
                 font=FONTS["h2"], anchor="w").pack(anchor="w")
        tk.Label(col, text="Numerical Methods", bg=COLORS["bg"], fg=COLORS["muted_inv"],
                 font=FONTS["tiny"], anchor="w").pack(anchor="w")

        tk.Frame(self.sidebar, bg=COLORS["bg_alt"], height=1
                 ).pack(fill="x", padx=16, pady=(4, 12))

        for key, icon, label, _cls in NAV:
            self._make_nav_button(key, icon, label)

        tk.Frame(self.sidebar, bg=COLORS["bg"]).pack(fill="both", expand=True)

        tk.Label(self.sidebar, text="v2.0  •  Python 3.9+",
                 bg=COLORS["bg"], fg=COLORS["muted_inv"], font=FONTS["tiny"]
                 ).pack(side="bottom", pady=14)

    def _make_nav_button(self, key, icon, label):
        f = tk.Frame(self.sidebar, bg=COLORS["bg"], cursor="hand2")
        f.pack(fill="x", padx=12, pady=1)

        bar = tk.Frame(f, bg=COLORS["bg"], width=4)
        bar.pack(side="left", fill="y")

        inner = tk.Frame(f, bg=COLORS["bg"])
        inner.pack(side="left", fill="x", expand=True, padx=6, pady=8)

        ic = tk.Label(inner, text=icon, bg=COLORS["bg"],
                      fg=COLORS["muted_inv"], font=(FONTS["body"][0], 12))
        ic.pack(side="left", padx=(4, 8))
        tx = tk.Label(inner, text=label, bg=COLORS["bg"],
                      fg=COLORS["muted_inv"], font=FONTS["body"], anchor="w")
        tx.pack(side="left")

        self._nav_buttons[key] = (f, inner, bar, ic, tx)

        def enter(_e):
            if self.current_page != key:
                for w in (f, inner, ic, tx):
                    w.configure(bg=COLORS["bg_alt"])
                ic.configure(fg=COLORS["primary"])

        def leave(_e):
            if self.current_page != key:
                for w in (f, inner, ic, tx):
                    w.configure(bg=COLORS["bg"])
                ic.configure(fg=COLORS["muted_inv"])

        for w in (f, inner, ic, tx):
            w.bind("<Button-1>", lambda _e, k=key: self._show(k))
            w.bind("<Enter>", enter)
            w.bind("<Leave>", leave)

    # ================================================================ routing
    def _show(self, key):
        if self.current_page == key:
            return

        # un-highlight previous
        if self.current_page and self.current_page in self._nav_buttons:
            f, inner, bar, ic, tx = self._nav_buttons[self.current_page]
            for w in (f, inner, ic, tx):
                w.configure(bg=COLORS["bg"])
            bar.configure(bg=COLORS["bg"])
            ic.configure(fg=COLORS["muted_inv"])
            tx.configure(fg=COLORS["muted_inv"], font=FONTS["body"])

        # highlight new
        f, inner, bar, ic, tx = self._nav_buttons[key]
        for w in (f, inner, ic, tx):
            w.configure(bg=COLORS["bg_alt"])
        bar.configure(bg=COLORS["primary"])
        ic.configure(fg=COLORS["primary"])
        tx.configure(fg=COLORS["text_inv"], font=FONTS["body_b"])

        # swap page
        for child in self.page_container.winfo_children():
            child.pack_forget()

        page_meta = next((m for m in NAV if m[0] == key), None)
        self.header_title.configure(text=page_meta[2])
        self.header_sub.configure(text="  ·  " + PAGE_SUBTITLES.get(key, ""))

        if key not in self._pages:
            cls = page_meta[3]
            self._pages[key] = cls(self.page_container, self)
        page = self._pages[key]
        page.pack(fill="both", expand=True)
        page.on_show()
        self.current_page = key

    # ================================================================ API
    def set_status(self, text, kind="info"):
        self.status_var.set(text)
        bg = {"info": COLORS["primary"],
              "ok":   COLORS["success"],
              "warn": COLORS["warning"],
              "err":  COLORS["danger"]}.get(kind, COLORS["primary"])
        self._status_bar.configure(bg=bg)
        self._status_label.configure(bg=bg)

    def run_solvers(self):
        try:
            self.problem.validate()
        except ValueError as exc:
            self.set_status(f"⚠ {exc}", "err")
            return False
        self.set_status("Running solvers…")
        self.update_idletasks()
        self.results = self.problem.run_all()
        best = self.problem.best(self.results)
        if best:
            f = self.problem.friction_factor(best[1]["root"])
            self.set_status(
                f"✔ f ≈ {f:.6f}  ·  best method: {best[0]}  ·  "
                f"|F| = {abs(self.problem.F(best[1]['root'])):.2e}", "ok")
        else:
            self.set_status("✖ No method converged — check bracket and guesses.", "err")
        return True

    # ================================================================ shortcuts
    def _bind_shortcuts(self):
        self.bind("<F5>",             lambda _e: self._shortcut_solve())
        self.bind("<Control-Return>", lambda _e: self._shortcut_solve())
        self.bind("<Control-r>",      lambda _e: self._shortcut_reset())

    def _shortcut_solve(self):
        self._show("solver")
        self.after(20, self._run_and_refresh)

    def _run_and_refresh(self):
        if self.run_solvers() and "solver" in self._pages:
            self._pages["solver"]._refresh_table()
        # refresh currently visible page if it's a plot
        if self.current_page in ("convergence", "function", "iterations"):
            self._pages[self.current_page].on_show()

    def _shortcut_reset(self):
        if "solver" in self._pages:
            self._pages["solver"]._on_reset()


def launch():
    app = App()
    app.mainloop()