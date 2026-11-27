# Comparing Numerical Methods for a Real Engineering Equation

A Python 3.9+ desktop application for comparing five manually implemented
root-finding methods on the Colebrook equation. The interface uses Tkinter,
with Matplotlib plots and NumPy for plot sampling and summary statistics.

## Engineering context: Colebrook equation

The Colebrook–White relation is used to estimate the Darcy–Weisbach friction
factor for turbulent flow in a rough circular pipe:

\[
\frac{1}{\sqrt f}=-2\log_{10}\left(\frac{\epsilon}{3.7D}
+\frac{2.51}{Re\sqrt f}\right).
\]

Set \(x=1/\sqrt f\). The root-finding residual is

\[
F(x)=x+2\log_{10}\left(\frac{\epsilon}{3.7D}+\frac{2.51x}{Re}\right)=0,
\qquad f=\frac{1}{x^2}.
\]

Here ε is absolute roughness (m), D is pipe inside diameter (m), and Re is
the dimensionless Reynolds number. The default example is ε=0.0002 m,
D=0.05 m, Re=50000.

## Numerical methods

All algorithms are implemented in `methods.py`; no SciPy or pre-built root
finder is used.

1. **Bisection:** requires a sign-changing bracket. It repeatedly halves the
   interval containing the root. It is robust and has guaranteed linear
   convergence for a continuous function with a valid bracket.
2. **False Position (Regula Falsi):** draws a secant through the bracket
   endpoints and uses its x-intercept, retaining a sign-changing bracket.
   It is usually faster than bisection but can stagnate when one endpoint
   remains fixed.
3. **Newton–Raphson:** uses \(x_{n+1}=x_n-F(x_n)/F'(x_n)\). The application
   supplies the analytical Colebrook derivative, and also offers a centered
   finite-difference derivative option. It is locally quadratic near a
   simple root but depends on a good initial guess.
4. **Secant:** approximates the derivative from two previous iterates.
   It avoids an analytical derivative and has superlinear local convergence,
   but may fail if successive residuals are nearly equal.
5. **Fixed-point iteration:** uses
   \(x_{n+1}=g(x_n)=-2\log_{10}(\epsilon/(3.7D)+2.51x_n/Re)\).
   This is algebraically equivalent to the Colebrook equation. Convergence
   depends on the local contraction condition \(|g'(x^*)|<1\).

Each solver returns an estimate, iteration count, a full history
(iteration, iterate, residual, absolute step change), and a convergence flag.
The GUI also reports elapsed wall-clock time and an empirical convergence
order estimate. The empirical order is approximate and becomes unreliable
when errors approach floating-point precision.

## Project structure

```text
colebrook_numerical_methods/
├── equation.py       # Colebrook residual, derivative, fixed-point map
├── methods.py        # Five root-finding algorithms, independent of GUI
├── gui.py            # Tkinter interface and Matplotlib plots
├── main.py           # Application entry point
├── requirements.txt
└── README.md
```

## Run the application

Python 3.9 or newer is required. Tkinter is included with most standard
Python installations (on some Linux distributions install the OS package
`python3-tk`).

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python main.py
```

Enter ε, D, Re, tolerance, iteration limit, bracket and initial guesses.
Select **Solve / Compare**. The tabs show a method comparison, semi-log
residual decay, the residual function with roots/iteration paths, and the
iteration history for a selected method. Green rows indicate convergence;
red rows indicate failure.

## Screenshots

_Add application screenshots here after running the program._

- Main comparison tab: `screenshots/comparison.png`
- Convergence plot: `screenshots/convergence.png`
- Function plot: `screenshots/function.png`
- Iteration details: `screenshots/iterations.png`

## Brief result analysis

For the default turbulent-flow case, the Colebrook residual is smooth and
monotone over the physically relevant positive-x range. Newton–Raphson is
typically the iteration-count winner when started near the solution because
its analytical derivative gives rapid local (quadratic) convergence.
The secant method is often close while avoiding derivative evaluation.
Bisection is the most dependable when its bracket is valid, but its
convergence is only linear. False Position preserves the bracket and may
reduce the iteration count, although endpoint stagnation is possible.
The fixed-point map is a contraction for many ordinary pipe-flow inputs and
therefore converges reliably in this example, but its speed depends on the
map derivative.

The fastest wall-clock method can differ from the fewest-iteration method:
for such a small scalar problem, Python call and GUI timing overhead can
dominate. The most accurate result should be judged by the final absolute
residual \(|F(x)|\), not only by the displayed number of decimal places.
Actual rankings depend on tolerance, bracket, and starting guesses; use the
comparison table rather than treating one ranking as universal.

## Notes

- The equation is the turbulent-flow Colebrook relation. For laminar flow,
  the conventional Darcy friction factor is \(64/Re\), and Colebrook should
  not be used as the laminar-flow model.
- A valid bisection/false-position bracket must have opposite residual signs.
- Newton and open methods can leave the physically meaningful domain if
  supplied poor starting values; invalid logarithm arguments are reported.

## Made By:

- Syed Hamza Afzaal (Software Engineer)