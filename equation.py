"""Colebrook equation and its mathematical reformulations."""
import math


def colebrook_F(x, epsilon, diameter, reynolds):
    """Evaluate F(x) for x = 1/sqrt(f).

    Args:
        x: Reciprocal square-root friction factor.
        epsilon: Absolute pipe roughness in metres.
        diameter: Pipe inside diameter in metres.
        reynolds: Reynolds number (dimensionless).
    Returns:
        The scalar residual F(x).
    Raises:
        ValueError: If physical inputs or logarithm argument are invalid.
    """
    if epsilon < 0 or diameter <= 0 or reynolds <= 0:
        raise ValueError("Require ε ≥ 0, D > 0, and Re > 0.")
    arg = epsilon / (3.7 * diameter) + 2.51 * x / reynolds
    if arg <= 0:
        raise ValueError("Colebrook logarithm argument must be positive.")
    return x + 2.0 * math.log10(arg)


def colebrook_derivative(x, epsilon, diameter, reynolds):
    """Return the analytical derivative dF/dx.

    Args:
        x: Evaluation point.
        epsilon: Absolute roughness in metres.
        diameter: Pipe diameter in metres.
        reynolds: Reynolds number.
    Returns:
        Analytical derivative of the Colebrook residual.
    """
    arg = epsilon / (3.7 * diameter) + 2.51 * x / reynolds
    if arg <= 0:
        raise ValueError("Colebrook logarithm argument must be positive.")
    return 1.0 + (2.0 / math.log(10.0)) * (2.51 / reynolds) / arg


def colebrook_fixed_point(x, epsilon, diameter, reynolds):
    """Evaluate the fixed-point map g(x) = -2 log10(A + Bx).

    Args:
        x: Current iterate.
        epsilon: Absolute roughness in metres.
        diameter: Pipe diameter in metres.
        reynolds: Reynolds number.
    Returns:
        The next fixed-point iterate.
    """
    arg = epsilon / (3.7 * diameter) + 2.51 * x / reynolds
    if arg <= 0:
        raise ValueError("Fixed-point logarithm argument must be positive.")
    return -2.0 * math.log10(arg)
