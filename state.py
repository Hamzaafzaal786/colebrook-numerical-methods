"""Problem model: validation + solver orchestration (independent of GUI)."""

import math
import time
from dataclasses import dataclass, field

from equation import colebrook_F, colebrook_derivative, colebrook_fixed_point
from methods import bisection, false_position, newton_raphson, secant, fixed_point


@dataclass
class Problem:
    epsilon: float = 0.0002
    diameter: float = 0.05
    reynolds: float = 50000.0
    tol: float = 1e-6
    max_iter: int = 100
    a: float = 1.0
    b: float = 20.0
    x0: float = 7.0
    x1: float = 8.0
    numeric_derivative: bool = False

    # ---- validation ----
    def validate(self):
        if self.epsilon < 0:
            raise ValueError("Roughness ε must be ≥ 0.")
        if self.diameter <= 0:
            raise ValueError("Diameter D must be > 0.")
        if self.reynolds <= 0:
            raise ValueError("Reynolds number must be > 0.")
        if self.tol <= 0:
            raise ValueError("Tolerance must be > 0.")
        if self.max_iter < 1:
            raise ValueError("Maximum iterations must be ≥ 1.")
        if self.a >= self.b:
            raise ValueError("Bracket must satisfy a < b.")

    # ---- residual helpers ----
    def F(self, x):
        return colebrook_F(x, self.epsilon, self.diameter, self.reynolds)

    def dF(self, x):
        return colebrook_derivative(x, self.epsilon, self.diameter, self.reynolds)

    def g(self, x):
        return colebrook_fixed_point(x, self.epsilon, self.diameter, self.reynolds)

    # ---- run all ----
    def run_all(self) -> dict:
        self.validate()
        f, df, g = self.F, self.dF, self.g
        jobs = [
            ("Bisection",       lambda: bisection(f, self.a, self.b, self.tol, self.max_iter)),
            ("False Position",  lambda: false_position(f, self.a, self.b, self.tol, self.max_iter)),
            ("Newton-Raphson",  lambda: newton_raphson(f, df, self.x0, self.tol,
                                                       self.max_iter, self.numeric_derivative)),
            ("Secant",          lambda: secant(f, self.x0, self.x1, self.tol, self.max_iter)),
            ("Fixed-Point",     lambda: fixed_point(f, g, self.x0, self.tol, self.max_iter)),
        ]
        results = {}
        for name, job in jobs:
            t0 = time.perf_counter()
            try:
                r = job()
                r["time_ms"] = (time.perf_counter() - t0) * 1000.0
            except (ValueError, ZeroDivisionError, OverflowError) as exc:
                r = {"root": float("nan"), "iterations": 0, "history": [],
                     "converged": False, "message": str(exc), "time_ms": 0.0}
            results[name] = r
        return results

    # ---- summary helpers ----
    def friction_factor(self, x_root):
        return 1.0 / (x_root * x_root)

    def best(self, results):
        valid = [(n, r) for n, r in results.items()
                 if r["converged"] and math.isfinite(r["root"])]
        if not valid:
            return None
        return min(valid, key=lambda z: abs(self.F(z[1]["root"])))

    def empirical_order(self, history, root):
        errors = [abs(item[1] - root) for item in history]
        est = []
        for i in range(2, len(errors)):
            e0, e1, e2 = errors[i - 2:i + 1]
            if min(e0, e1, e2) > 1e-15 and e0 != e1 and e1 != e2:
                try:
                    v = math.log(e2 / e1) / math.log(e1 / e0)
                    if math.isfinite(v) and 0.1 < v < 3.5:
                        est.append(v)
                except (ValueError, ZeroDivisionError):
                    pass
        if not est:
            return None
        est.sort()
        return est[len(est) // 2]