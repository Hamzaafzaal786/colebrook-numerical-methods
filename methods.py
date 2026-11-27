"""From-scratch scalar root-finding algorithms.

All solvers return a dictionary with root, iterations, history, converged,
message. Each history item is (iteration, x_n, f(x_n), absolute_step_error).
"""
import math


def _record(history, n, x, fx, error):
    """Append one consistently formatted iteration record."""
    history.append((n, float(x), float(fx), float(error)))


def _result(root, history, converged, message, iteration_offset=0):
    """Build the common result object returned by every solver."""
    return {
        "root": float(root),
        "iterations": max(0, (history[-1][0] if history else 0) + iteration_offset),
        "history": history,
        "converged": bool(converged),
        "message": message,
    }


def bisection(func, a, b, tol=1e-6, max_iter=100):
    """Find a root by repeatedly halving a sign-changing bracket.

    Args: func function; a,b bracket endpoints; tol stopping tolerance;
          max_iter maximum iterations.
    Returns: Standard solver result dictionary.
    """
    history = []
    fa, fb = func(a), func(b)
    if fa == 0:
        _record(history, 0, a, fa, 0)
        return _result(a, history, True, "Exact endpoint root.")
    if fb == 0:
        _record(history, 0, b, fb, 0)
        return _result(b, history, True, "Exact endpoint root.")
    if fa * fb > 0:
        return _result(a, history, False, "Invalid bracket: F(a) and F(b) have the same sign.")
    previous = None
    for n in range(1, max_iter + 1):
        c = (a + b) / 2.0
        fc = func(c)
        err = abs(c - previous) if previous is not None else abs(b - a) / 2.0
        _record(history, n, c, fc, err)
        if abs(fc) <= tol or err <= tol:
            return _result(c, history, True, "Converged.")
        if fa * fc < 0:
            b, fb = c, fc
        else:
            a, fa = c, fc
        previous = c
    return _result(c, history, False, "Maximum iterations reached.")


def false_position(func, a, b, tol=1e-6, max_iter=100):
    """Find a bracketed root using the regula-falsi secant intersection.

    Args: func function; a,b sign-changing bracket; tol tolerance;
          max_iter maximum iterations.
    Returns: Standard solver result dictionary.
    """
    history = []
    fa, fb = func(a), func(b)
    if fa * fb > 0:
        return _result(a, history, False, "Invalid bracket: endpoints do not straddle a root.")
    if fa == 0:
        _record(history, 0, a, fa, 0)
        return _result(a, history, True, "Exact endpoint root.")
    if fb == 0:
        _record(history, 0, b, fb, 0)
        return _result(b, history, True, "Exact endpoint root.")
    previous = None
    for n in range(1, max_iter + 1):
        denom = fb - fa
        if abs(denom) < 1e-15:
            return _result((a+b)/2, history, False, "Division by nearly zero.")
        c = (a * fb - b * fa) / denom
        fc = func(c)
        err = abs(c - previous) if previous is not None else abs(b - a)
        _record(history, n, c, fc, err)
        if abs(fc) <= tol or err <= tol:
            return _result(c, history, True, "Converged.")
        if fa * fc < 0:
            b, fb = c, fc
        else:
            a, fa = c, fc
        previous = c
    return _result(c, history, False, "Maximum iterations reached.")


def newton_raphson(func, derivative, x0, tol=1e-6, max_iter=100,
                   numerical_derivative=False):
    """Apply Newton's tangent-line iteration.

    Args: func residual; derivative analytical derivative or None;
          x0 initial guess; tol tolerance; max_iter iteration limit;
          numerical_derivative selects a centered finite-difference slope.
    Returns: Standard solver result dictionary.
    """
    history = []
    x = float(x0)
    fx = func(x)
    _record(history, 0, x, fx, 0)
    for n in range(1, max_iter + 1):
        if numerical_derivative or derivative is None:
            h = 1e-6 * max(1.0, abs(x))
            slope = (func(x + h) - func(x - h)) / (2.0 * h)
        else:
            slope = derivative(x)
        if abs(slope) < 1e-14:
            return _result(x, history, False, "Derivative is zero or too small.")
        xn = x - fx / slope
        fn = func(xn)
        err = abs(xn - x)
        _record(history, n, xn, fn, err)
        if abs(fn) <= tol or err <= tol:
            return _result(xn, history, True, "Converged.")
        x, fx = xn, fn
    return _result(x, history, False, "Maximum iterations reached.")


def secant(func, x0, x1, tol=1e-6, max_iter=100):
    """Approximate Newton's method using a secant through two iterates.

    Args: func residual; x0,x1 initial guesses; tol tolerance;
          max_iter maximum iterations.
    Returns: Standard solver result dictionary.
    """
    history = []
    f0, f1 = func(x0), func(x1)
    _record(history, 0, x0, f0, 0)
    _record(history, 1, x1, f1, abs(x1-x0))
    for n in range(2, max_iter + 2):
        denom = f1 - f0
        if abs(denom) < 1e-15:
            return _result(x1, history, False, "Secant denominator is zero or too small.", -1)
        x2 = x1 - f1 * (x1 - x0) / denom
        f2 = func(x2)
        err = abs(x2 - x1)
        _record(history, n, x2, f2, err)
        if abs(f2) <= tol or err <= tol:
            return _result(x2, history, True, "Converged.", -1)
        x0, f0, x1, f1 = x1, f1, x2, f2
    return _result(x1, history, False, "Maximum iterations reached.", -1)


def fixed_point(func, mapping, x0, tol=1e-6, max_iter=100):
    """Iterate x_(n+1)=g(x_n), checking the original residual func(x).

    Args: func original root residual; mapping fixed-point map g;
          x0 initial guess; tol tolerance; max_iter iteration limit.
    Returns: Standard solver result dictionary.
    """
    history = []
    x = float(x0)
    fx = func(x)
    _record(history, 0, x, fx, 0)
    for n in range(1, max_iter + 1):
        xn = mapping(x)
        fn = func(xn)
        err = abs(xn - x)
        _record(history, n, xn, fn, err)
        if abs(fn) <= tol or err <= tol:
            return _result(xn, history, True, "Converged.")
        x = xn
    return _result(x, history, False, "Maximum iterations reached.")
