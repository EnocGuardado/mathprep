"""Functions: evaluation, composition, and inverse functions."""

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Function:
    """Represents a mathematical function.

    Supported types: "linear" (f(x) = ax + b) or "quadratic" (f(x) = ax^2 + bx + c).
    Coefficients are stored so that formatting can follow textbook style:
    no "1x", no "+ -5", no zero terms.
    """

    type: str
    a: int
    b: int
    c: int = 0

    def __str__(self) -> str:
        """Return textbook-style representation."""
        if self.type == "linear":
            return _format_linear(self)
        return _format_quadratic(self)


def _format_linear(func: Function) -> str:
    """Write linear function f(x) = ax + b in textbook style."""
    # No "1x", no "+ -5", no zero terms
    if func.a == 1:
        x_part = "x"
    elif func.a == -1:
        x_part = "-x"
    else:
        x_part = f"{func.a}x"

    if func.b == 0:
        return f"f(x) = {x_part}"
    elif func.b > 0:
        return f"f(x) = {x_part} + {func.b}"
    else:
        return f"f(x) = {x_part} - {abs(func.b)}"


def _format_quadratic(func: Function) -> str:
    """Write quadratic function f(x) = ax^2 + bx + c in textbook style."""
    # No "1x", no "+ -5", no zero terms
    parts: list[str] = []

    # x^2 term
    if func.a != 0:
        if func.a == 1:
            parts.append("x^2")
        elif func.a == -1:
            parts.append("-x^2")
        else:
            parts.append(f"{func.a}x^2")

    # x term: use absolute value in term, sign handled by display
    if func.b != 0:
        if func.b == 1:
            term = "x"
        elif func.b == -1:
            term = "x"
        else:
            term = f"{abs(func.b)}x"
        if parts:
            if func.b > 0:
                parts.append(f"+ {term}")
            else:
                parts.append(f"- {term}")
        else:
            # First term, just show it (no leading +)
            parts.append(term if func.b > 0 else f"- {term}")

    # constant term
    if func.c != 0:
        if parts:
            if func.c > 0:
                parts.append(f"+ {func.c}")
            else:
                parts.append(f"- {abs(func.c)}")
        else:
            parts.append(str(func.c) if func.c > 0 else f"- {abs(func.c)}")

    left = " ".join(parts) if parts else "0"
    return f"f(x) = {left}"


def _evaluate_quadratic(func: Function, x: int) -> int:
    """Evaluate quadratic function at x: ax^2 + bx + c."""
    return func.a * x * x + func.b * x + func.c


def _evaluate_linear(func: Function, x: int) -> int:
    """Evaluate linear function at x: ax + b."""
    return func.a * x + func.b


def _compose_linear_quadratic(f: Function, g: Function, x: int) -> int:
    """Compose f(g(x)) where f is linear and g is quadratic."""
    g_val = _evaluate_quadratic(g, x)
    return _evaluate_linear(f, g_val)


def _inverse_linear(func: Function, y: int) -> int:
    """Find f^-1(y) for linear f(x) = ax + b.

    That is, solve ax + b = y for x: x = (y - b) / a.
    Assumes the answer is a whole number.
    """
    return (y - func.b) // func.a


class Step(dict):
    """One step in a solution, with an instruction and the result after it.

    Behaves like a dict (for compatibility with tests that use ["result"])
    and also has .instruction and .result attributes.
    """

    def __init__(self, instruction: str, result: str):
        super().__init__(instruction=instruction, result=result)
        self._instruction = instruction
        self._result = result

    @property
    def instruction(self) -> str:
        return self._instruction

    @property
    def result(self) -> str:
        return self._result


def solve_level1(func: Function, x: int) -> list[Step]:
    """Level 1: evaluate a quadratic function f(x) at x = x_val.

    The answer is always a whole number.
    Substituted negative numbers are shown in brackets, e.g. 2(-2)^2 - 3(-2) + 1.
    """
    answer = _evaluate_quadratic(func, x)

    # Build the substituted expression for step 1
    # We need to handle the sign of x_val for brackets
    x_str = f"({x})" if x < 0 else str(x)

    # x^2 term: func.a * x^2
    if func.a == 1:
        x2_str = f"{x_str}^2"
    elif func.a == -1:
        x2_str = f"-{x_str}^2"
    else:
        x2_str = f"{func.a}{x_str}^2"

    # x term: func.b * x
    terms: list[str] = [x2_str]
    if func.b != 0:
        if func.b == 1:
            x_b_str = f"+ {x_str}"
        elif func.b == -1:
            if x > 0:
                x_b_str = f"- {x_str}"
            else:
                x_b_str = f"+ {-func.b}{x_str}"
        else:
            x_b_str = f"{func.b}{x_str}"
        terms.append(x_b_str)

    # constant term
    if func.c != 0:
        if func.c > 0:
            terms.append(f"+ {func.c}")
        else:
            terms.append(f"- {abs(func.c)}")

    substituted = " ".join(terms)

    # Step 2: evaluate powers and multiply
    # Compute each term's signed value
    terms_val: list[str] = []
    x2_signed = func.a * x * x
    terms_val.append(str(x2_signed))
    if func.b != 0:
        x_signed = func.b * x
        terms_val.append(str(x_signed))
    if func.c != 0:
        terms_val.append(str(func.c))

    # Format as "8 + 6 + 1" or "8 - 6 + 1" etc.
    if len(terms_val) == 1:
        step2_result = terms_val[0]
    else:
        # Format: first term, then " + " or " - " for each subsequent term
        result_parts: list[str] = [terms_val[0]]
        for v in terms_val[1:]:
            if v.startswith("-"):
                result_parts.append(f" - {v[1:]}")
            else:
                result_parts.append(f" + {v}")
        step2_result = "".join(result_parts)

    # Step 3: add to get the final answer
    step3_instruction = "Add to get the final answer."
    step3_result = str(answer)

    return [
        Step(instruction="Substitute x = {x} into the function.".format(x=x), result=substituted),
        Step(instruction="Evaluate the powers and multiply.", result=step2_result),
        Step(instruction=step3_instruction, result=step3_result),
    ]


def solve_level2(f: Function, g: Function, x: int) -> list[Step]:
    """Level 2: compose f(g(x)) where f is linear and g is quadratic.

    Works out the inner function g(x) first, then substitutes into f(x).
    """
    # Evaluate inner function g(x)
    g_val = _evaluate_quadratic(g, x)
    # Compose f(g(x))
    answer = _compose_linear_quadratic(f, g, x)

    # Step 1: Evaluate the inner function g(x_val)
    # Build the expression for g(x_val)
    x_str = f"({x})" if x < 0 else str(x)

    # g(x) = a*x^2 + b*x + c
    terms_g: list[str] = []
    # x^2 term
    if g.a != 0:
        if g.a == 1:
            terms_g.append(f"{x_str}^2")
        elif g.a == -1:
            terms_g.append(f"-{x_str}^2")
        else:
            terms_g.append(f"{g.a}{x_str}^2")
    # x term
    if g.b != 0:
        if g.b == 1:
            terms_g.append(f"+ {x_str}")
        elif g.b == -1:
            if x > 0:
                terms_g.append(f"- {x_str}")
            else:
                terms_g.append(f"+ {-g.b}{x_str}")
        else:
            terms_g.append(f"{g.b}{x_str}")
    # constant term
    if g.c != 0:
        if g.c > 0:
            terms_g.append(f"+ {g.c}")
        else:
            terms_g.append(f"- {abs(g.c)}")

    g_expr = " ".join(terms_g)

    # Step 2: Substitute the inner result into f(x)
    # f(inner) = p * inner + q
    inner_str = str(g_val) if g_val >= 0 else f"({g_val})"
    # f(x) = a*x + b, so f(inner) = a * inner + b
    f_terms: list[str] = []
    if f.a == 1:
        f_terms.append(f"{inner_str}")
    elif f.a == -1:
        f_terms.append(f"-{inner_str}")
    else:
        f_terms.append(f"{f.a}{inner_str}")
    if f.b != 0:
        if f.b > 0:
            f_terms.append(f"+ {f.b}")
        else:
            f_terms.append(f"- {abs(f.b)}")

    substituted_f = " ".join(f_terms)

    # Step 3: Evaluate to get the final answer
    step3_instruction = "Evaluate to get the final answer."
    step3_result = str(answer)

    return [
        Step(instruction="Evaluate the inner function g(x).", result=g_expr),
        Step(instruction="Substitute the result into f(x).", result=substituted_f),
        Step(instruction=step3_instruction, result=step3_result),
    ]


def solve_level3(func: Function, y: int) -> list[Step]:
    """Level 3: find the inverse function value f^-1(y).

    f^-1(y) is the x for which f(x) = y, then solve that equation.
    """
    # The answer is f^-1(y) = (y - b) / a for f(x) = ax + b
    answer = _inverse_linear(func, y)

    # Step 1: Explain what inverse means
    # f^{-1}(y) is the x for which f(x) = y
    step1_instruction = f"Find f^({-1})({y}) by solving f(x) = {y}."
    # Step 2: Set up the equation and show the solving process
    # f(x) = a*x + b = y
    # a*x = y - b
    # x = (y - b) / a
    a, b = func.a, func.b
    equation_str = f"{a}x + {b} = {y}"
    # Solve: a*x = y - b
    # x = (y - b) / a
    solve_str = f"x = ({y} - {b}) / {a} = {answer}"

    # Step 3: State the answer
    step3_instruction = "State the inverse function value."
    # Use plain text for the inverse notation
    step3_result = f"f^({-1})({y}) = {answer}"

    return [
        Step(instruction=step1_instruction, result=equation_str),
        Step(instruction="Solve for x.", result=solve_str),
        Step(instruction=step3_instruction, result=step3_result),
    ]


# Module-level solve namespace: solve.Level1, solve.Level2, solve.Level3
# This allows: from mathprep.functions import solve; solve.Level1(func, x)
_solve_level1 = solve_level1
_solve_level2 = solve_level2
_solve_level3 = solve_level3


class _SolveNamespace:
    """Namespace holding the solve functions per level."""

    def Level1(self, func: Function, x: int) -> list[Step]:
        return _solve_level1(func, x)

    def Level2(self, f: Function, g: Function, x: int) -> list[Step]:
        return _solve_level2(f, g, x)

    def Level3(self, func: Function, y: int) -> list[Step]:
        return _solve_level3(func, y)


solve = _SolveNamespace()


LEVELS: dict[int, str] = {
    1: "Evaluate a function: f(x) = 2x^2 - 3x + 1. Find f(-2).",
    2: "Compose two functions: f(x) = 2x + 1, g(x) = x^2 - 3. Find f(g(2)).",
    3: "Use an inverse function: f(x) = 3x - 5. Find f^-1(7).",
}


def new_problem(level: int, rng: random.Random) -> dict:
    """Generate a random problem for the given level.

    The problem is returned as a dict suitable for solve().
    new_problem() never loops forever; it deterministically generates valid problems.
    """
    if level == 1:
        # Level 1: evaluate quadratic function at x_val
        # Generate coefficients that produce a whole-number answer by hand
        # f(x) = ax^2 + bx + c, choose small coefficients
        a = rng.choice([2, 3, 4, 5])
        b = rng.choice([-3, -2, -1, 1, 2, 3])
        c = rng.choice([1, 2, 3, 4, 5])
        # Choose x_val that makes the answer reasonably small
        x_val = rng.choice([-2, -1, 1, 2])
        # Verify the answer is a whole number (it always will be with integer inputs)
        func = Function("quadratic", a, b, c)
        return {"func": func, "x": x_val}

    elif level == 2:
        # Level 2: compose f(g(x)) where f is linear, g is quadratic
        # f(x) = px + q, g(x) = rx^2 + sx + t
        # Choose values so that f(g(x_val)) is a whole number (always true with integers)
        p = rng.choice([2, 3, 4, 5])
        q = rng.choice([-3, -2, -1, 1, 2, 3])
        r = rng.choice([1, 2, 3, 4])
        s = rng.choice([-2, -1, 1, 2])
        t = rng.choice([1, 2, 3])
        # Choose x_val
        x_val = rng.choice([-2, -1, 1, 2])
        f = Function("linear", p, q)
        g = Function("quadratic", r, s, t)
        return {"f": f, "g": g, "x": x_val}

    elif level == 3:
        # Level 3: find f^-1(y) for linear f(x) = ax + b
        # Choose a, b such that (y - b) / a is a whole number
        # and the function follows textbook style (no "1x", no "+ -5", no zero terms)
        a = rng.choice([2, 3, 4, 5])  # avoid a=1 to keep it interesting
        b = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        # Choose y such that (y - b) is divisible by a
        # y = a * k + b for some whole number k (the answer)
        k = rng.choice([1, 2, 3, 4, 5, 6, 7])  # answer is k
        y = a * k + b
        func = Function("linear", a, b)
        return {"func": func, "y": y}

    else:
        raise ValueError(f"Unknown level: {level}")
