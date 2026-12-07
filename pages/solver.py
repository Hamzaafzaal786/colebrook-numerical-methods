"""Solver page: input panel, run button, comparison table, analysis box."""

import math
import tkinter as tk
from tkinter import messagebox, ttk

from theme import COLORS, FONTS, METHOD_COLORS
from widgets import Card, LabeledEntry, ScrollFrame, flat_button
from state import Problem


INPUTS = [
    # (key, label, hint, section, var-type)
    ("epsilon",  "Roughness ε (m)",      "e.g. 0.0002",   "physics"),
    ("diameter", "Diameter D (m)",       "> 0",           "physics"),
    ("reynolds", "Reynolds Re (–)",      "turbulent > 4000", "physics"),
    ("tol",      "Tolerance",            "e.g. 1e-6",     "solver"),
    ("max_iter", "Max iterations",       "≥ 1",           "solver"),
    ("a",        "Bracket lower a",      "F(a)≠F(b) sign", "guesses"),
    ("b",        "Bracket upper b",      "a < b",          "guesses"),
    ("x0",       "Initial x₀",           "for open methods", "guesses"),
    ("x1",       "Second x₁",            "for secant",      "guesses"),
]

SECTION_META = {
    "physics": ("🔵 Physics",      COLORS["primary"], COLORS["primary_bg"]),
    "solver":  ("🟠 Solver",       COLORS["warning"], COLORS["warning_bg"]),
    "guesses": ("🟣 Method Guesses", COLORS["accent"], COLORS["accent_bg"]),
}


class SolverPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["surface"])
        self.app = app
        self.vars = {}
        self.entries = {}
        self._build()

    # ---------------------------------------------------------------- build
    def _build(self):
        paned = tk.PanedWindow(self, orient="horizontal", bg=COLORS["surface"],
                               sashwidth=1, sashrelief="flat", bd=0)
        paned.pack(fill="both", expand=True)

        left = tk.Frame(paned, bg=COLORS["surface_alt"], width=340)
        left.pack_propagate(False)
        paned.add(left, minsize=320, stretch="never")

        right = tk.Frame(paned, bg=COLORS["surface"])
        paned.add(right, stretch="always")

        self._build_left(left)
        self._build_right(right)

    def _build_left(self, parent):
        # bottom actions
        actions = tk.Frame(parent, bg=COLORS["surface_alt"])
        actions.pack(side="bottom", fill="x", padx=14, pady=14)

        flat_button(actions, "▶  Solve / Compare", kind="success",
                    command=self._on_solve).pack(fill="x", pady=(0, 6))
        flat_button(actions, "↺  Reset defaults", kind="warning",
                    command=self._on_reset).pack(fill="x")

        # scrollable input area
        scroll = ScrollFrame(parent, bg=COLORS["surface_alt"])
        scroll.pack(fill="both", expand=True)

        inner = scroll.body
        card = Card(inner, accent=COLORS["primary"])
        card.pack(fill="x", padx=14, pady=14)

        last_section = None
        for key, label, hint, section in INPUTS:
            if section != last_section:
                meta = SECTION_META[section]
                head = tk.Frame(card.content, bg=meta[2])
                head.pack(fill="x", pady=(10 if last_section else 0, 6))
                tk.Label(head, text=meta[0], bg=meta[2], fg=meta[1],
                         font=FONTS["h3"], anchor="w", padx=8, pady=4).pack(fill="x")
                last_section = section

            p = self.app.problem
            default = getattr(p, key)
            var = tk.StringVar(value=str(default))
            self.vars[key] = var
            entry = LabeledEntry(card.content, label, var, hint=hint,
                                 key=key, on_change=self._validate_one)
            entry.pack(fill="x", pady=(0, 6))
            self.entries[key] = entry

        # numeric-derivative toggle
        self.numeric_deriv = tk.BooleanVar(value=self.app.problem.numeric_derivative)
        ttk.Checkbutton(card.content, text="Newton: use numerical derivative",
                        variable=self.numeric_deriv).pack(anchor="w", pady=(10, 0))

    def _build_right(self, parent):
        header = tk.Frame(parent, bg=COLORS["surface"])
        header.pack(fill="x", padx=20, pady=(16, 0))
        tk.Label(header, text="Method comparison", bg=COLORS["surface"],
                 fg=COLORS["text"], font=FONTS["h1"]).pack(side="left")

        # table
        table_card = Card(parent, accent=COLORS["success"])
        table_card.pack(fill="both", expand=True, padx=20, pady=12)

        cols = ("method", "root", "residual", "iter", "conv", "time")
        self.tree = ttk.Treeview(table_card.content, columns=cols, show="headings",
                                 height=8)
        heads = ("Method", "Root x", "|F(root)|", "Iterations", "Converged", "Time (ms)")
        widths = (160, 110, 110, 80, 90, 90)
        for c, h, w in zip(cols, heads, widths):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor="center", stretch=True)
        sb = ttk.Scrollbar(table_card.content, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.tag_configure("best", background=COLORS["success_bg"],
                                foreground=COLORS["success"])
        self.tree.tag_configure("ok",   foreground=COLORS["text"])
        self.tree.tag_configure("bad",  foreground=COLORS["danger"])

        # analysis
        analysis = Card(parent, title="🧠  Analysis", accent=COLORS["accent"])
        analysis.pack(fill="x", padx=20, pady=(0, 16))
        self.analysis_var = tk.StringVar(value="Run the solver to see analysis.")
        tk.Label(analysis.content, textvariable=self.analysis_var,
                 bg=COLORS["surface"], fg=COLORS["text"], font=FONTS["small"],
                 justify="left", anchor="w", wraplength=760).pack(fill="x")

    # ---------------------------------------------------------------- input sync
    def _read_into_problem(self):
        p = self.app.problem
        p.epsilon  = float(self.vars["epsilon"].get())
        p.diameter = float(self.vars["diameter"].get())
        p.reynolds = float(self.vars["reynolds"].get())
        p.tol      = float(self.vars["tol"].get())
        p.max_iter = int(self.vars["max_iter"].get())
        p.a        = float(self.vars["a"].get())
        p.b        = float(self.vars["b"].get())
        p.x0       = float(self.vars["x0"].get())
        p.x1       = float(self.vars["x1"].get())
        p.numeric_derivative = self.numeric_deriv.get()

    def _validate_one(self, key):
        txt = self.vars[key].get().strip()
        ok = False
        try:
            if key == "max_iter":
                ok = txt.isdigit() and int(txt) >= 1
            else:
                float(txt); ok = True
        except ValueError:
            ok = False
        self.entries[key].set_valid(ok)

    # ---------------------------------------------------------------- actions
    def _on_reset(self):
        # 1. Recreate a fresh Problem object with default values
        p = Problem()
        self.app.problem = p
        self.app.results = {}

        # 2. Reset all the text entry boxes in the GUI
        for key in self.vars:
            if hasattr(p, key):
                self.vars[key].set(str(getattr(p, key)))
                
        # 3. Reset the checkbox and clear any red validation borders
        self.numeric_deriv.set(p.numeric_derivative)
        for e in self.entries.values():
            e.set_valid(True)

        # 4. Clear the comparison table and analysis box
        for row in self.tree.get_children():
            self.tree.delete(row)
        self.analysis_var.set("Run the solver to see analysis.")

        # 5. Update the status bar and refresh other pages
        self.app.set_status("↺ Defaults restored.", "info")
        if self.app.current_page in ("convergence", "function", "iterations", "home"):
            self.app._pages[self.app.current_page].on_show()

    def _on_solve(self):
        try:
            self._read_into_problem()
        except ValueError:
            messagebox.showerror("Input error", "All fields must contain valid numbers.")
            return
        if not self.app.run_solvers():
            return
        self._refresh_table()

    def _refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        p = self.app.problem
        results = self.app.results
        best = p.best(results)
        best_name = best[0] if best else None

        for name, r in results.items():
            root = r["root"]
            resid = abs(p.F(root)) if math.isfinite(root) else float("nan")
            tag = "best" if name == best_name else ("ok" if r["converged"] else "bad")
            self.tree.insert("", "end", values=(
                name, f"{root:.8g}", f"{resid:.2e}",
                r["iterations"], "✅" if r["converged"] else "❌",
                f'{r["time_ms"]:.2f}'), tags=(tag,))

        if best:
            fastest_iter = min((n for n, r in results.items()
                                if r["converged"]),
                               key=lambda n: results[n]["iterations"])
            fastest_time = min((n for n, r in results.items()
                                if r["converged"]),
                               key=lambda n: results[n]["time_ms"])
            orders = []
            for n, r in results.items():
                if not r["converged"]:
                    continue
                o = p.empirical_order(r["history"], r["root"])
                orders.append(f"{n}: {o:.2f}" if o is not None else f"{n}: n/a")
            self.analysis_var.set(
                f"🏆 Fewest iterations: {fastest_iter} "
                f"({results[fastest_iter]['iterations']}).\n"
                f"🎯 Lowest residual: {best_name}.\n"
                f"⚡ Fastest wall-clock: {fastest_time}.\n"
                f"📐 Empirical order p ≈ " + "; ".join(orders))
        else:
            self.analysis_var.set("⚠ No method converged. Check bracket and guesses.")

    # ---------------------------------------------------------------- page lifecycle
    def on_show(self):
        if self.app.results:
            self._refresh_table()