"""
===============================================================
NUMERICAL METHODS SOLVER - STUDENT STARTER TEMPLATE
===============================================================

"""

import tkinter as tk
from tkinter import ttk, messagebox
import math
import sympy as sp


# ---------------------------------------------------------------
# SECTION 1: MATHEMATICAL EXPRESSION INPUT
# ---------------------------------------------------------------
# The user types an equation as text. SymPy parses the text, then
# lambdify converts it into a normal Python function that accepts x.
# Example: "x**2 - 4" becomes a function f(x).

x_symbol = sp.Symbol("x")

ALLOWED_FUNCTIONS = {
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "exp": sp.exp,
    "log": sp.log,
    "sqrt": sp.sqrt,
    "abs": sp.Abs,
}


def make_function(expression_text):
    """Convert an expression string into a callable Python function."""
    expression_text = expression_text.strip().replace("^", "**")

    if not expression_text:
        raise ValueError("Please enter a mathematical expression.")

    try:
        expression = sp.sympify(
            expression_text,
            locals={"x": x_symbol, **ALLOWED_FUNCTIONS}
        )

        # Reject variables other than x, e.g. y or z.
        if expression.free_symbols - {x_symbol}:
            raise ValueError("Only the variable x is allowed.")

        function = sp.lambdify(x_symbol, expression, modules=["math"])

        function.expr = expression
        function.symbol = x_symbol
        return function

    except Exception as error:
        raise ValueError(f"Invalid expression: {error}") from error



# ---------------------------------------------------------------
# SECTION 2: COMMON HELPER FUNCTIONS
# ---------------------------------------------------------------
# These helpers are shared by the three algorithms.
# Keeping them here avoids repeating the same code.

def safe_evaluate(function, value):
    """
    Evaluate f(value) safely.
    Return a finite number, or None if the expression is undefined.
    """
    try:
        answer = float(function(value))
        if math.isfinite(answer):
            return answer
        return None
    except (ValueError, TypeError, ZeroDivisionError, OverflowError):
        return None


def make_result(root=None, iterations=0, error=None,
                status="Not Run", history=None, message=""):
    """
    Use one consistent result format for every method.
    The GUI reads these keys to display the result.
    """
    return {
        "root": root,
        "iterations": iterations,
        "error": error,
        "status": status,
        "history": history or [],
        "message": message,
    }


def is_continuous_on(function, a, b):
    """Decide whether f is continuous on the closed interval [a, b].

    Uses the SymPy expression kept in function.expr.
    Returns (result, reason) where result is:
        True  -> continuity proven
        False -> a discontinuity / undefined point exists in [a, b]
        None  -> SymPy cannot decide ("Cannot Verify")
    """
    expression = getattr(function, "expr", None)
    if expression is None:
        return None, "The symbolic form of f is not available."
    try:
        # Exact rationals (1.5 -> 3/2) let SymPy decide reliably.
        exact = sp.nsimplify(expression, rational=True)
        interval = sp.Interval(sp.nsimplify(a, rational=True),
                               sp.nsimplify(b, rational=True))
        domain = sp.calculus.util.continuous_domain(
            exact, x_symbol, interval)
        missing = sp.Complement(interval, domain)  # points of [a,b] outside the domain
        inside = True if missing.is_empty is True else (
            False if missing.is_empty is False else None)
    except Exception as error:
        return None, f"SymPy could not decide continuity ({error})."
    if inside is True:
        return True, f"f is continuous on [{a}, {b}]."
    if inside is False:
        return False, (f"f is not continuous on [{a}, {b}] (it has a "
                       "discontinuity or is undefined inside the interval).")
    return None, "SymPy could not decide continuity on [a, b]."


def format_value(value, tolerance):
    """Round value to the d decimal places implied by tolerance = 10**(-d)."""
    if value is None:
        return None
    d = max(1, round(-math.log10(tolerance)))
    return round(value, d)


def check_bracket(function, a, b):
    """Common checks for the interval methods (Bisection, False Position).

    Checks: a < b and finite; f(a), f(b) defined and finite; continuity on
    [a, b]; an endpoint root, or a sign change f(a)*f(b) < 0.
    Returns (applicable, status, message).
    """
    if not (math.isfinite(a) and math.isfinite(b)):
        return False, "Not Applicable", "a and b must be finite numbers."
    if a >= b:
        return False, "Not Applicable", (
            f"Invalid interval: a must be less than b (a={a}, b={b}).")

    fa = safe_evaluate(function, a)
    fb = safe_evaluate(function, b)
    if fa is None or fb is None:
        bad = "f(a)" if fa is None else "f(b)"
        return False, "Not Applicable", (
            f"{bad} is undefined or not finite.")

    continuous, reason = is_continuous_on(function, a, b)
    if continuous is None:
        return False, "Cannot Verify", reason + " The method is not executed."
    if continuous is False:
        return False, "Not Applicable", reason

    if fa == 0 or fb == 0:
        which = "a" if fa == 0 else "b"
        return True, "Applicable", (
            f"{reason} Endpoint {which} is already a root.")
    if fa * fb < 0:
        return True, "Applicable", (
            f"{reason} f(a)={fa:.6g} and f(b)={fb:.6g} have opposite signs, "
            "so a root exists (Intermediate Value Theorem).")
    return False, "Not Applicable", (
        f"f(a)={fa:.6g} and f(b)={fb:.6g} have the same sign, so a root is "
        "not guaranteed in [a, b].")



# ---------------------------------------------------------------
# SECTION 3: METHOD APPLICABILITY CHECKS - STUDENT TASKS
# ---------------------------------------------------------------
# Students must implement ALL THREE validation functions below.
# The GUI already calls them before running the algorithms.
# Do not delete the functions or change their return format.
#
# Every check must return THREE values:
#     applicable: bool         -> True only when conditions are verified
#     status: str              -> "Applicable", "Not Applicable", or
#                                 "Cannot Verify"
#     message: str             -> explain the decision to the user
#
# If conditions are NOT verified, return False so the solver does
# not execute the method. Never assume that an unverified method works.
#
# Important: A sign change alone does not establish continuity.
# A numerical sample alone cannot prove a function is continuous.
# For Fixed Point, checking g(x0) alone does NOT prove convergence.


def check_bisection(function, a, b):
    """STUDENT TODO: Decide whether Bisection can be used on [a, b].

    Check that:
      1. a < b and the endpoints are valid finite numbers.
      2. f(a) and f(b) are defined and finite.
      3. An endpoint root is handled correctly, OR f(a)*f(b) < 0.
      4. Continuity on [a,b] is justified (not just assumed from samples).

    If continuity cannot be established, return "Cannot Verify".
    Return (bool, status, explanation).
    """
    
    applicable, status, reason = check_bracket(function, a, b)

    if applicable:
        return True, "Applicable", (
            f"Bisection is applicable on [{a}, {b}]. {reason} "
            "Halving the interval keeps the root bracketed, so the method "
            "is guaranteed to converge.")
    if status == "Cannot Verify":
        return False, "Cannot Verify", (
            f"Bisection cannot be verified on [{a}, {b}]. {reason}")
    return False, "Not Applicable", (
        f"Bisection is not applicable on [{a}, {b}]. {reason}")


def check_false_position(function, a, b):
    """STUDENT TODO: Decide whether False Position can be used.

    Check the bracketing requirements, continuity, endpoint roots,
    and that the formula denominator f(b) - f(a) is nonzero when
    a new approximation is needed.

    Return (bool, status, explanation).
    """
    applicable, status, reason = check_bracket(function, a, b)
    if not applicable:
        return False, status, (
            f"False Position is not applicable on [{a}, {b}]. {reason}")

    fa = safe_evaluate(function, a)
    fb = safe_evaluate(function, b)
    if fa == 0 or fb == 0:
        return True, "Applicable", (
            f"False Position is applicable on [{a}, {b}]. {reason}")

    denominator = fb - fa
    if denominator == 0 or not math.isfinite(denominator):
        return False, "Not Applicable", (
            "False Position needs a finite, nonzero denominator "
            "f(b) - f(a) to calculate a new approximation.")

    return True, "Applicable", (
        f"False Position is applicable on [{a}, {b}]. {reason} "
        "The denominator f(b) - f(a) is finite and nonzero.")


def check_fixed_point(g_function, x0):
    """STUDENT TODO: Check whether Fixed Point is suitable.

    Check that g(x) is provided and g(x0) is defined and finite.
    Justify an interval containing x0 such that g maps it into
    itself and an appropriate convergence criterion holds, e.g.
    |g'(x)| < 1 throughout that interval (sufficient, not necessary).
    If the conditions cannot be verified, return "Cannot Verify".

    Return (bool, status, explanation).


  
    """
    if g_function is None:
        return False, "Not Applicable", (
            "Fixed Point needs g(x). Please enter g(x) such that x = g(x).")
    if x0 is None or not math.isfinite(x0):
        return False, "Not Applicable", "x0 must be a finite number."

    gx0 = safe_evaluate(g_function, x0)
    if gx0 is None:
        return False, "Not Applicable", (
            f"g(x0) is undefined or not finite at x0 = {x0}.")

    expression = getattr(g_function, "expr", None)
    if expression is None:
        return False, "Cannot Verify", (
            "The symbolic form of g is not available, so |g'(x)| < 1 "
            "cannot be checked. The method is not executed.")

    try:
        derivative = sp.diff(expression, x_symbol)
        slope_at_x0 = abs(float(derivative.subs(x_symbol, x0)))
    except Exception:
        slope_at_x0 = None

    # If |g'(x0)| > 1, no interval around x0 can satisfy |g'| < 1.
    if slope_at_x0 is not None and math.isfinite(slope_at_x0) \
            and slope_at_x0 > 1:
        return False, "Not Applicable", (
            f"|g'(x0)| = {slope_at_x0:.6g} > 1, so the convergence "
            "condition |g'(x)| < 1 fails at x0. The iteration is expected "
            "to move away from a fixed point near x0.")

    for left, right in _candidate_intervals(g_function, x0):
        continuous, _ = is_continuous_on(g_function, left, right)
        if continuous is not True:
            continue
        L = _max_abs_on(derivative, left, right)
        if L is None or L >= 1:
            continue
        g_low, g_high = _range_on(expression, left, right)
        if g_low is None or g_low < left or g_high > right:
            continue
        return True, "Applicable", (
            f"Fixed Point is applicable. On I = [{left:g}, {right:g}], "
            f"which contains x0 = {x0}: g is continuous, g maps I into "
            f"itself (g(I) = [{g_low:.6g}, {g_high:.6g}]), and "
            f"max |g'(x)| = {L:.6g} < 1. By the fixed point theorem g has "
            "exactly one fixed point in I and the iteration converges to "
            "it from x0.")

    return False, "Cannot Verify", (
        "Could not find an interval around x0 on which g is continuous, "
        "maps the interval into itself, and has |g'(x)| < 1. Convergence "
        "is not guaranteed, so the method is not executed.")


def _candidate_intervals(g_function, x0):
    """Candidate intervals I containing x0 to test in check_fixed_point.

    1. The smallest interval holding x0 and its first iterates, padded
       (this follows the iteration, so it also works when the fixed point
       is not centred on x0).
    2. Intervals centred on x0 with a few fixed radii.
    Endpoints are rounded outward to 4 decimals to keep SymPy fast.
    """
    points = [x0]
    x = x0
    for _ in range(30):
        x = safe_evaluate(g_function, x)
        if x is None or abs(x) > 1e6:
            break
        points.append(x)

    low, high = min(points), max(points)
    width = high - low
    candidates = []
    for pad in (0.05, 0.25, 0.5):
        extra = max(pad * width, pad * 0.1)
        candidates.append((low - extra, high + extra))
    for r in (0.1, 0.25, 0.5, 1.0):
        candidates.append((x0 - r, x0 + r))

    result = []
    for left, right in candidates:
        interval = (math.floor(left * 1e4) / 1e4, math.ceil(right * 1e4) / 1e4)
        if interval not in result:
            result.append(interval)
    return result


def _range_on(expression, a, b):
    """Return (min, max) of expression on [a, b] using SymPy, or (None, None)."""
    try:
        interval = sp.Interval(sp.nsimplify(a, rational=True),
                               sp.nsimplify(b, rational=True))
        low = float(sp.calculus.util.minimum(expression, x_symbol, interval))
        high = float(sp.calculus.util.maximum(expression, x_symbol, interval))
        if math.isfinite(low) and math.isfinite(high):
            return low, high
    except Exception:
        pass
    return None, None


def _max_abs_on(expression, a, b):
    """Return max |expression| on [a, b] using SymPy, or None if unknown."""
    low, high = _range_on(expression, a, b)
    if low is None:
        return None
    return max(abs(low), abs(high))


# ---------------------------------------------------------------
# SECTION 4: NUMERICAL ALGORITHMS - STUDENT IMPLEMENTATION
# ---------------------------------------------------------------
# The function headers and expected return format are provided.
# Students must write the algorithm steps in the TODO areas.
#
# Every method must return a dictionary containing:
# root, iterations, error, status, history, message.
#
# history is a list. Each item contains:
# iteration, approximation, error.
# The GUI uses this list to display the iteration table.


def bisection_method(function, a, b, tolerance, max_iterations):
    """
    TODO - STUDENT TASK: Implement the Bisection Method.

    Mathematical idea:
        midpoint = (a + b) / 2

    Suggested steps:
        1. Evaluate f(a) and f(b).
        2. If an endpoint is a root, return it.
        3. Calculate the midpoint c.
        4. Evaluate f(c).
        5. Keep the half-interval where the sign changes.
        6. Calculate the approximate error and save the iteration.
        7. Stop when the error is within tolerance or f(c) == 0.

    Return the standard result dictionary using make_result().

    Error used: after computing c from the bracket [a, b], the root lies
    in [a, b], so |root - c| <= (b - a) / 2. This bound is the error.
    """
    fa = safe_evaluate(function, a)
    fb = safe_evaluate(function, b)
    if fa is None or fb is None:
        return make_result(status="Failed",
                           message="f(a) or f(b) is undefined.")

    # Steps 1-2: an endpoint is already a root.
    if fa == 0 or fb == 0:
        root = a if fa == 0 else b
        return make_result(
            root=format_value(root, tolerance), iterations=0, error=0.0,
            status="Converged",
            history=[{"iteration": 0,
                      "approximation": format_value(root, tolerance),
                      "error": 0.0}],
            message="An endpoint is an exact root.")

    if fa * fb > 0:
        return make_result(status="Failed",
                           message="f(a) and f(b) have the same sign.")

    history = []
    c = error = None
    for iteration in range(1, max_iterations + 1):
        # Steps 3-4: midpoint and f(c).
        c = (a + b) / 2
        fc = safe_evaluate(function, c)
        if fc is None:
            return make_result(
                root=None, iterations=iteration - 1, error=error,
                status="Failed", history=history,
                message=f"f(c) is undefined at c = {c} (iteration {iteration}).")

        # Step 6: error bound for this midpoint, then save the step.
        error = (b - a) / 2
        history.append({"iteration": iteration,
                        "approximation": format_value(c, tolerance),
                        "error": error})

        # Step 7: stop on an exact root or when the error is small enough.
        if fc == 0 or error < tolerance:
            return make_result(
                root=format_value(c, tolerance), iterations=iteration,
                error=error, status="Converged", history=history,
                message="Bisection converged.")

        # Step 5: keep the half that still contains the sign change.
        if fa * fc < 0:
            b, fb = c, fc
        else:
            a, fa = c, fc

    return make_result(
        root=format_value(c, tolerance), iterations=max_iterations,
        error=error, status="Max Iterations Reached", history=history,
        message=f"Stopped after {max_iterations} iterations.")


def false_position_method(function, a, b, tolerance, max_iterations):
    """
    Estimate a root by interpolating between the interval endpoints.
    Each iteration keeps the sub-interval where the function changes sign.
    """
    fa = safe_evaluate(function, a)
    fb = safe_evaluate(function, b)
    if fa is None or fb is None:
        return make_result(status="Failed",
                           message="f(a) or f(b) is undefined.")

    if fa == 0 or fb == 0:
        root = a if fa == 0 else b
        return make_result(
            root=format_value(root, tolerance), iterations=0, error=0.0,
            status="Converged",
            history=[{"iteration": 0,
                      "approximation": format_value(root, tolerance),
                      "error": 0.0}],
            message="An endpoint is an exact root.")

    if fa * fb > 0:
        return make_result(status="Failed",
                           message="f(a) and f(b) have the same sign.")

    history = []
    c_old = None
    c = None
    error = None
    for iteration in range(1, max_iterations + 1):
        denominator = fb - fa
        if denominator == 0 or not math.isfinite(denominator):
            return make_result(
                root=format_value(c_old, tolerance),
                iterations=iteration - 1, error=error, status="Failed",
                history=history,
                message="The denominator f(b) - f(a) is zero or not finite.")

        c = b - fb * (b - a) / denominator
        if not math.isfinite(c):
            return make_result(
                root=format_value(c_old, tolerance),
                iterations=iteration - 1, error=error, status="Failed",
                history=history,
                message="The False Position approximation is not finite.")

        fc = safe_evaluate(function, c)
        if fc is None:
            return make_result(
                root=format_value(c_old, tolerance),
                iterations=iteration - 1, error=error, status="Failed",
                history=history,
                message=f"f(c) is undefined at c = {c} "
                        f"(iteration {iteration}).")

        error = abs(c - c_old) if c_old is not None else None
        if fc == 0:
            error = 0.0
        history.append({"iteration": iteration,
                        "approximation": format_value(c, tolerance),
                        "error": error})

        if fc == 0 or (error is not None and error < tolerance):
            return make_result(
                root=format_value(c, tolerance), iterations=iteration,
                error=error, status="Converged", history=history,
                message="False Position converged.")

        if fa * fc < 0:
            b, fb = c, fc
        else:
            a, fa = c, fc
        c_old = c

    return make_result(
        root=format_value(c, tolerance), iterations=max_iterations,
        error=error, status="Max Iterations Reached", history=history,
        message=f"Stopped after {max_iterations} iterations.")


def fixed_point_method(g_function, x0, tolerance, max_iterations):
    """
    Fixed Point Iteration: x_(n+1) = g(x_n).

    error = |x_(n+1) - x_n|. Stops with "Converged" when error < tolerance,
    "Diverged" when g becomes undefined or the values blow up, or
    "Max Iterations Reached".
    """
    limit = 1e12  # Values beyond this are treated as growing without bound.
    history = []
    x_old = x0
    error = None

    for iteration in range(1, max_iterations + 1):
        x_new = safe_evaluate(g_function, x_old)
        if x_new is None or abs(x_new) > limit:
            return make_result(
                root=None, iterations=iteration - 1, error=error,
                status="Diverged", history=history,
                message=(f"g(x) became undefined or too large at iteration "
                         f"{iteration} (x = {x_old})."))

        error = abs(x_new - x_old)
        history.append({"iteration": iteration,
                        "approximation": format_value(x_new, tolerance),
                        "error": error})

        if error < tolerance:
            return make_result(
                root=format_value(x_new, tolerance), iterations=iteration,
                error=error, status="Converged", history=history,
                message="Fixed Point Iteration converged.")
        x_old = x_new

    return make_result(
        root=format_value(x_old, tolerance), iterations=max_iterations,
        error=error, status="Max Iterations Reached", history=history,
        message=f"Stopped after {max_iterations} iterations.")


# ---------------------------------------------------------------
# SECTION 5: MANUAL MODE
# ---------------------------------------------------------------
# Manual mode runs ONLY the method selected by the user.
# First it checks applicability. If the check fails, the algorithm
# is not called.


def solve_selected_method(method_name, data):
    """Validate and run the method selected in Manual Mode."""

    if method_name == "Bisection":
        applicable, check_status, check_message = check_bisection(
            data["f"], data["a"], data["b"]
        )
    elif method_name == "False Position":
        applicable, check_status, check_message = check_false_position(
            data["f"], data["a"], data["b"]
        )
    elif method_name == "Fixed Point":
        applicable, check_status, check_message = check_fixed_point(
            data["g"], data["x0"]
        )
    else:
        raise ValueError(f"Unknown method: {method_name}")

    # Do not execute an algorithm when its preliminary check fails.
    if not applicable:
        result = make_result(status="Not Run", message=check_message)
        result.update(method=method_name, applicability=check_status)
        return result

    # Call the student's implementation for the selected method.
    if method_name == "Bisection":
        result = bisection_method(
            data["f"], data["a"], data["b"],
            data["tolerance"], data["max_iterations"]
        )
    elif method_name == "False Position":
        result = false_position_method(
            data["f"], data["a"], data["b"],
            data["tolerance"], data["max_iterations"]
        )
    else:
        result = fixed_point_method(
            data["g"], data["x0"],
            data["tolerance"], data["max_iterations"]
        )

    result["method"] = method_name
    result["applicability"] = check_status
    result["message"] = check_message
    return result


# ---------------------------------------------------------------
# SECTION 6: AUTOMATIC MODE - STUDENT IMPLEMENTATION
# ---------------------------------------------------------------
# This function is called when the user clicks "Compare All Methods".
# Students must:
#   1. Check all three methods before running any of them.
#   2. Run only methods whose checks pass.
#   3. Keep methods that fail to converge out of the "best" decision.
#   4. Compare successful methods using the same d-derived tolerance.
#   5. Recommend the successful method with the fewest iterations.
#   6. Explain why each method was run or skipped.
#
# If no method converges, clearly report that no suitable solution
# was obtained.


def compare_all_methods(data):
    f, g = data.get("f"), data.get("g")
    a, b, x0 = data.get("a"), data.get("b"), data.get("x0")
    tolerance = data["tolerance"]
    max_iterations = data["max_iterations"]
    d = data.get("d", max(1, round(-math.log10(tolerance))))

    # Step 1: check ALL three methods before running any of them.
    def interval_check(checker, name):
        if f is None:
            return False, "Not Applicable", (
                f"{name} needs f(x), but f(x) was not entered.")
        if a is None or b is None:
            return False, "Not Applicable", (
                f"{name} needs the interval [a, b], but a or b was not "
                "entered.")
        return checker(f, a, b)

    plan = [
        ("Bisection",
         interval_check(check_bisection, "Bisection"),
         lambda: bisection_method(f, a, b, tolerance, max_iterations)),
        ("False Position",
         interval_check(check_false_position, "False Position"),
         lambda: false_position_method(f, a, b, tolerance, max_iterations)),
        ("Fixed Point",
         check_fixed_point(g, x0),
         lambda: fixed_point_method(g, x0, tolerance, max_iterations)),
    ]

    results = []
    lines = []

    for name, (applicable, check_status, check_message), runner in plan:
        # Steps 2-3: exclude methods that are not applicable / cannot be verified.
        if not applicable:
            result = make_result(status="Not Run", message=check_message)
            result.update(method=name, applicability=check_status)
            results.append(result)
            lines.append(f"- {name}: NOT RUN ({check_status}). {check_message}")
            continue

        # Step 4: run only the applicable methods.
        result = runner()
        result["method"] = name
        result["applicability"] = check_status
        results.append(result)

        if result["status"] == "Converged":
            lines.append(
                f"- {name}: RUN (Applicable). Converged to "
                f"{result['root']} in {result['iterations']} iterations "
                f"(error {result['error']}).")
        else:
            lines.append(
                f"- {name}: RUN (Applicable) but did not succeed - "
                f"{result['status']}. {result['message']}")

    # Steps 5-6: compare converged methods (same tolerance), recommend best.
    converged = [r for r in results if r["status"] == "Converged"]
    header = f"Tolerance used for all methods: 10^-{d} = {tolerance:g}\n"

    if not converged:
        summary = ("No suitable solution was obtained: no method both "
                   "satisfied its conditions and converged.")
        return results, header + "\n".join(lines) + "\n\n" + summary

    best = min(converged, key=lambda r: (
        r["iterations"], r["error"] if r["error"] is not None else 0.0))
    best["recommended"] = True

    summary = (f"RECOMMENDED: {best['method']} - fewest iterations "
               f"({best['iterations']}), root = {best['root']}.")
    summary += ("\nIterations: " + ", ".join(
        f"{r['method']} = {r['iterations']}" for r in converged) + ".")
    return results, header + "\n".join(lines) + "\n\n" + summary

# ---------------------------------------------------------------
# SECTION 7: GUI APPLICATION
# ---------------------------------------------------------------
# The GUI is supplied to students. It collects inputs, calls the
# functions above, and displays the results. Students do not need
# to write the GUI unless the instructor asks for modifications.


class NumericalMethodsApp(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Intelligent Numerical Methods Solver")
        self.geometry("1120x760")
        self.minsize(950, 650)
        self._build_gui()

    def _build_gui(self):
        """Create and arrange all visible GUI elements."""

        main = ttk.Frame(self, padding=15)
        main.pack(fill="both", expand=True)

        ttk.Label(
            main, text="Numerical Methods Solver",
            font=("Segoe UI", 22, "bold")
        ).pack(anchor="w")

        ttk.Label(
            main,
            text="Bisection  |  False Position  |  Fixed Point Iteration"
        ).pack(anchor="w", pady=(0, 12))

        # Input fields.
        input_frame = ttk.LabelFrame(main, text="Problem Inputs", padding=12)
        input_frame.pack(fill="x")

        self.input_vars = {
            "f(x) = 0": tk.StringVar(value=""),
            "g(x)": tk.StringVar(value=""),
            "a": tk.StringVar(value=""),
            "b": tk.StringVar(value=""),
            "x0": tk.StringVar(value=""),
            "d": tk.StringVar(value=""),
        }

        layout = [
            ("f(x) = 0", "f(x) = 0", 0, 0, 2),
            ("g(x) for Fixed Point", "g(x)", 0, 2, 2),
            ("a", "a", 1, 0, 1),
            ("b", "b", 1, 1, 1),
            ("Initial guess x0", "x0", 1, 2, 1),
            ("d (Decimal Places)", "d", 1, 3, 1),
        ]

        for label, key, row, col, span in layout:
            field = ttk.Frame(input_frame)
            field.grid(row=row, column=col, columnspan=span,
                       sticky="ew", padx=5, pady=5)
            ttk.Label(field, text=label).pack(anchor="w")
            ttk.Entry(field, textvariable=self.input_vars[key]).pack(fill="x")

        for col in range(5):
            input_frame.columnconfigure(col, weight=1)

        # Method selection and action buttons.
        action_frame = ttk.LabelFrame(main, text="Solving Mode", padding=12)
        action_frame.pack(fill="x", pady=10)

        self.method_var = tk.StringVar(value="Bisection")

        ttk.Label(action_frame, text="Select method:").pack(side="left", padx=5)
        ttk.Combobox(
            action_frame, textvariable=self.method_var,
            values=["Bisection", "False Position", "Fixed Point"],
            state="readonly", width=18
        ).pack(side="left", padx=5)

        ttk.Button(
            action_frame, text="Check & Solve Selected Method",
            command=self._manual_clicked
        ).pack(side="left", padx=6)

        ttk.Button(
            action_frame, text="Compare All Methods",
            command=self._compare_clicked
        ).pack(side="left", padx=6)

        ttk.Button(
            action_frame, text="Clear Results",
            command=self._clear
        ).pack(side="left", padx=6)

        self.status_var = tk.StringVar(
            value="Enter the problem data and choose a solving mode."
        )
        ttk.Label(main, textvariable=self.status_var, wraplength=1050).pack(
            anchor="w", pady=5
        )

        # Main results table: one row for each method executed/checked.
        result_frame = ttk.LabelFrame(main, text="Method Results", padding=10)
        result_frame.pack(fill="both", expand=True)

        columns = ("method", "applicability", "root",
                   "iterations", "error", "status")
        self.result_table = ttk.Treeview(
            result_frame, columns=columns, show="headings", height=6
        )

        header_names = {
            "method": "Method",
            "applicability": "Applicability",
            "root": "Approximate Root",
            "iterations": "Iterations",
            "error": "Approx. Error",
            "status": "Execution Status",
        }
        column_widths = {
            "method": 145, "applicability": 155, "root": 165,
            "iterations": 90, "error": 140, "status": 175,
        }

        for col in columns:
            self.result_table.heading(col, text=header_names[col])
            self.result_table.column(
                col, width=column_widths[col], anchor="center"
            )
        self.result_table.pack(fill="x")

        # Explanation messages and iteration history.
        bottom = ttk.Frame(result_frame)
        bottom.pack(fill="both", expand=True, pady=(10, 0))

        message_frame = ttk.LabelFrame(
            bottom, text="Validation / Recommendation", padding=8
        )
        message_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))

        self.message_box = tk.Text(message_frame, height=10, wrap="word")
        self.message_box.pack(fill="both", expand=True)

        history_frame = ttk.LabelFrame(
            bottom, text="Iteration Details", padding=8
        )
        history_frame.pack(side="left", fill="both", expand=True, padx=(5, 0))

        self.history_table = ttk.Treeview(
            history_frame,
            columns=("iteration", "approximation", "error"),
            show="headings", height=10
        )
        for col, title, width in [
            ("iteration", "Iteration", 80),
            ("approximation", "Approximation", 170),
            ("error", "Approx. Error", 150),
        ]:
            self.history_table.heading(col, text=title)
            self.history_table.column(col, width=width, anchor="center")
        self.history_table.pack(fill="both", expand=True)

    def _read_inputs(self, mode="manual"):
        """Read only the fields required by the selected method.

        d is the number of requested decimal places. The program converts
        it to a stopping threshold of 10**(-d) internally. A safety limit
        of 1000 iterations is kept internally, not shown in the GUI.
        """
        method = self.method_var.get() if mode == "manual" else "Compare All"
        needs_bracket = method in ("Bisection", "False Position", "Compare All")
        needs_fixed = method in ("Fixed Point", "Compare All")

        def read_number(key):
            raw = self.input_vars[key].get().strip()
            if not raw:
                raise ValueError(f"Please enter {key}.")
            try:
                value = float(raw)
            except ValueError as error:
                raise ValueError(f"{key} must be a number.") from error
            if not math.isfinite(value):
                raise ValueError(f"{key} must be finite.")
            return value

        # All inputs start blank. Require f(x) for bracket-based methods;
        # g(x) and x0 are needed for Fixed Point only.
        f_text = self.input_vars["f(x) = 0"].get().strip()
        g_text = self.input_vars["g(x)"].get().strip()
        if needs_bracket and not f_text:
            raise ValueError("Please enter f(x) = 0.")
        if needs_fixed and not g_text:
            raise ValueError("Please enter g(x) for Fixed Point.")
        f_function = make_function(f_text) if f_text else None
        g_function = make_function(g_text) if g_text else None

        a = read_number("a") if needs_bracket else None
        b = read_number("b") if needs_bracket else None
        x0 = read_number("x0") if needs_fixed else None

        d_text = self.input_vars["d"].get().strip()
        if not d_text:
            raise ValueError("Please enter d (Decimal Places).")
        try:
            d = int(d_text)
        except ValueError as error:
            raise ValueError("d must be a whole number.") from error
        if not 1 <= d <= 12:
            raise ValueError("d must be between 1 and 12.")

        # Keep the algorithm signatures unchanged for the students.
        tolerance = 10 ** (-d)
        max_iterations = 1000  # Internal safety limit, not a GUI input.
        return {
            "f": f_function, "g": g_function,
            "a": a, "b": b, "x0": x0,
            "d": d, "tolerance": tolerance,
            "max_iterations": max_iterations,
        }

    def _manual_clicked(self):
        """Event handler for the Manual button."""
        try:
            data = self._read_inputs()
            result = solve_selected_method(self.method_var.get(), data)
            self._display_results([result], result.get("message", ""))
        except NotImplementedError as error:
            messagebox.showinfo("Student Implementation Needed", str(error))
        except Exception as error:
            messagebox.showerror("Input Error", str(error))

    def _compare_clicked(self):
        """Event handler for the Automatic Comparison button."""
        try:
            data = self._read_inputs(mode="compare")
            results, explanation = compare_all_methods(data)
            self._display_results(results, explanation)
        except NotImplementedError as error:
            messagebox.showinfo("Student Implementation Needed", str(error))
        except Exception as error:
            messagebox.showerror("Input Error", str(error))

    def _display_results(self, results, explanation):
        """Clear old output and display new result rows and iteration history."""

        for table in (self.result_table, self.history_table):
            for item in table.get_children():
                table.delete(item)

        self.message_box.delete("1.0", "end")
        self.message_box.insert("1.0", explanation or "No additional messages.")

        for result in results:
            self.result_table.insert(
                "", "end",
                values=(
                    result.get("method", ""),
                    result.get("applicability", ""),
                    result.get("root", "—"),
                    result.get("iterations", "—"),
                    result.get("error", "—"),
                    result.get("status", ""),
                )
            )

        # Display history for the first converged method.
        # In automatic mode, students may improve this to let the user
        # select which method's history should appear.
        successful = next(
            (r for r in results if r.get("status") == "Converged"), None
        )
        if successful:
            for row in successful.get("history", []):
                self.history_table.insert(
                    "", "end",
                    values=(
                        row.get("iteration"),
                        row.get("approximation"),
                        row.get("error"),
                    )
                )

        self.status_var.set("Results updated. See the tables and explanation.")

    def _clear(self):
        """Remove previous results and messages from the screen."""
        for table in (self.result_table, self.history_table):
            for item in table.get_children():
                table.delete(item)

        self.message_box.delete("1.0", "end")
        self.status_var.set("Results cleared.")


# ---------------------------------------------------------------
# SECTION 8: PROGRAM START
# ---------------------------------------------------------------
# This condition makes sure the GUI opens only when main.py is run
# directly, and not if another Python file imports it.

if __name__ == "__main__":
    app = NumericalMethodsApp()
    app.mainloop()
