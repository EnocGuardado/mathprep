"""Functions: evaluation, composition, and inverse functions."""

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Step:
    """One step in a solution, with an instruction and the result."""
    instruction: str
    result: str


@dataclass(frozen=True)
class Function:
    """Represents a mathematical function.

    Supported types: "linear" (f(x) = ax + b) or "quadratic" (f(x) = ax^2 + bx + c).
    Coefficients are stored so that formatting can follow textbook style:
    no "1x", no "+ -5", no zero terms.
    The string representation is the expression part only, without "f(x) = " prefix.
    """

    type: str
    a: int
    b: int
    c: int = 0

    def __str__(self) -> str:
        """Return textbook-style expression without 'f(x) = ' prefix."""
        if self.type == "linear":
            return _format_linear(self)
        return _format_quadratic(self)


def _format_linear(func: Function) -> str:
    """Write linear function expression ax + b in textbook style."""
    # No "1x", no "+ -5", no zero terms
    if func.a == 1:
        x_part = "x"
    elif func.a == -1:
        x_part = "-x"
    else:
        x_part = f"{func.a}x"

    if func.b == 0:
        return x_part
    elif func.b > 0:
        return f"{x_part} + {func.b}"
    else:
        return f"{x_part} - {abs(func.b)}"


def _format_quadratic(func: Function) -> str:
    """Write quadratic function expression ax^2 + bx + c in textbook style."""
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
    return left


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


def _format_substituted_expression(func: Function, x: int) -> str:
    """Format the substituted expression for a function with x replaced by a value.

    Every substituted number is put in brackets, even positive ones.
    Example: f(x) = 2x^2 + 3x + 1 at x = 2 gives "2(2)^2 + 3(2) + 1".
    Example: f(x) = 2x^2 - 3x + 1 at x = -2 gives "2(-2)^2 - 3(-2) + 1".
    Example: f(x) = 2x^2 - x + 1 at x = -2 gives "2(-2)^2 - (-2) + 1".
    """
    # Always use brackets around the substituted value
    x_str = f"({x})"

    # x^2 term: func.a * x^2
    if func.a == 1:
        x2_str = f"{x_str}^2"
    elif func.a == -1:
        x2_str = f"-{x_str}^2"
    else:
        x2_str = f"{func.a}{x_str}^2"

    # Build all terms
    terms: list[str] = [x2_str]

    # x term: func.b * x - handle special case b = -1
    if func.b != 0:
        if func.b == 1:
            terms.append(f"+ {x_str}")
        elif func.b == -1:
            terms.append(f"- {x_str}")
        elif func.b > 0:
            terms.append(f"+ {func.b}{x_str}")
        else:  # func.b < -1
            terms.append(f"- {abs(func.b)}{x_str}")

    # constant term
    if func.c != 0:
        if func.c > 0:
            terms.append(f"+ {func.c}")
        else:
            terms.append(f"- {abs(func.c)}")

    # Join terms: first term as-is, subsequent with " + " or " - " prefix
    result = terms[0]
    for term in terms[1:]:
        # term starts with "+ " or "- " (for b=±1) or "+\d" or "-\d"
        if term.startswith("+ "):
            result += f" + {term[2:]}"
        elif term.startswith("- "):
            result += f" - {term[2:]}"
        elif term.startswith("+"):
            result += f" + {term[1:]}"
        elif term.startswith("-"):
            result += f" - {term[1:]}"
        else:
            result += f" + {term}"
    return result


def solve_level1(func: Function, x: int) -> list[Step]:
    """Level 1: evaluate a quadratic function f(x) at x = x_val.

    The answer is always a whole number.
    Substituted negative numbers are shown in brackets, e.g. 2(-2)^2 - 3(-2) + 1.
    """
    # Build the substituted expression using the helper
    substituted = _format_substituted_expression(func, x)

    # Evaluate to get the final answer
    answer = _evaluate_quadratic(func, x)

    # Step 2: evaluate powers and multiply
    # Compute each term's signed value
    terms_val: list[int] = []
    x2_signed = func.a * x * x
    terms_val.append(x2_signed)
    if func.b != 0:
        x_signed = func.b * x
        terms_val.append(x_signed)
    if func.c != 0:
        terms_val.append(func.c)

    # Format as "8 + 6 + 1" or "8 - 6 + 1" etc.
    if len(terms_val) == 1:
        step2_result = str(terms_val[0])
    else:
        # Format: first term, then " + " or " - " for each subsequent term
        result_parts: list[str] = [str(terms_val[0])]
        for v in terms_val[1:]:
            if v < 0:
                result_parts.append(f" - {abs(v)}")
            else:
                result_parts.append(f" + {v}")
        step2_result = "".join(result_parts)

    # Step 3: add to get the final answer
    return [
        Step(
            instruction=f"Substitute x = {x} into the function.",
            result=substituted,
        ),
        Step(
            instruction="Evaluate the powers and multiply.",
            result=step2_result,
        ),
        Step(instruction="Add to get the final answer.", result=str(answer)),
    ]


def solve_level2(f: Function, g: Function, x: int) -> list[Step]:
    """Level 2: compose f(g(x)) where f is linear and g is quadratic.

    Works out the inner function g(x) first, then substitutes into f(x).
    Returns 4 steps:
    1. g(x) substituted expression: "g(2) = (2)^2 - 3"
    2. g(x) evaluated: "g(2) = 1"
    3. f(g(x)) substituted: "f(1) = 2(1) + 1"
    4. Final answer: "3"
    """
    # Evaluate inner function g(x)
    g_val = _evaluate_quadratic(g, x)

    # Compose f(g(x))
    answer = _compose_linear_quadratic(f, g, x)

    # Step 1: Evaluate the inner function g(x_val) - show substituted expression
    # Format as "g(2) = (2)^2 - 3"
    g_substituted = _format_substituted_expression(g, x)
    step1_result = f"g({x}) = {g_substituted}"

    # Step 2: Evaluate the inner function result
    # Format as "g(2) = 1"
    g_value_str = str(g_val) if g_val >= 0 else f"({g_val})"
    step2_result = f"g({x}) = {g_value_str}"

    # Step 3: Substitute the inner result into f(x)
    # f(x) = a*x + b, so f(inner) = a * inner + b
    inner_str = g_value_str

    # f(x) = a*x + b, so f(inner) = a * inner + b
    f_terms: list[str] = []
    if f.a == 1:
        f_terms.append(inner_str)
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

    # Step 4: Evaluate to get the final answer
    return [
        Step(instruction="Evaluate the inner function g(x).", result=step1_result),
        Step(instruction="State the value of g(x).", result=step2_result),
        Step(instruction="Substitute the result into f(x).", result=substituted_f),
        Step(instruction="Evaluate to get the final answer.", result=str(answer)),
    ]


def solve_level3(func: Function, y: int) -> list[Step]:
    """Level 3: find the inverse function value f^-1(y).

    f^-1(y) is the x for which f(x) = y, then solve that equation.
    Returns 3 steps:
    1. "3x - 5 = 7" - the equation
    2. "3x = 12" - after adding 5 to both sides
    3. "x = 4" - after dividing by 3
    """
    # The answer is f^-1(y) = (y - b) / a for f(x) = ax + b
    answer = _inverse_linear(func, y)

    # Step 1: Explain what inverse means and set up the equation
    # f^{-1}(y) is the x for which f(x) = y (without parentheses around -1)
    step1_instruction = f"Find f^-1({y}) by solving f(x) = {y}."
    # Step 2: Set up the equation and show the solving process - first move constant
    # f(x) = a*x + b = y
    # a*x = y - b
    a, b = func.a, func.b
    # Format the equation without "+ -" issues
    # If b is negative, show "ax - abs(b) = y" instead of "ax + -abs(b) = y"
    if b < 0:
        equation_str = f"{a}x - {abs(b)} = {y}"
    else:
        equation_str = f"{a}x + {b} = {y}"

    # Step 2: Show a*x = y - b
    # If b is negative, y - b = y + |b|, write as y + abs(b)
    # If b is positive, y - b = y - b
    if b < 0:
        # b is negative, so y - b = y + |b|
        after_move_str = f"x = ({y} + {abs(b)}) / {a} = {answer}"
        # But test expects two steps: first "3x = 12" then "x = 4"
        # So we split: step 2 shows "3x = 12", step 3 shows "x = 4"
        # Actually, looking at test: expected ["3x - 5 = 7", "3x = 12", "x = 4"]
        # So step 2 result should be "3x = 12" and step 3 result should be "x = 4"
        # Let me restructure:
        solve_step2 = f"{a}x = {y} + {abs(b)} = {a * answer + b}"  # no this is wrong
        # Actually: a*x = y - b, and b < 0 so y - b = y + |b|
        # The test expects: "3x = 12" then "x = 4"
        # So step 2: "3x = 12" which is a*x = y - b evaluated
        # step 3: "x = 4" which is the final answer
        # Let me just produce the two steps directly
        step2_result = f"{a}x = {y - b}"  # y - (-5) = y + 5, but we write y - b
        # Wait, if b = -5 and y = 7, then y - b = 7 - (-5) = 12, so "3x = 12"
        step3_result = f"x = {answer}"
    else:
        # b >= 0: y - b is normal subtraction
        step2_result = f"{a}x = {y - b}"
        step3_result = f"x = {answer}"

    # Step 3: State the answer
    # Use plain text for the inverse notation: f^-1(7) not f^(-1)(7)
    step3_instruction = "State the inverse function value."

    # Build the three steps
    steps = [
        Step(instruction=step1_instruction, result=equation_str),
        Step(instruction="Solve for x (add constant).", result=step2_result),
        Step(instruction=step3_instruction, result=step3_result),
    ]

    return steps


# Module-level solve namespace: solve.Level1, solve.Level2, solve.Level3
# This allows: from mathprep.functions import solve; solve.Level1(func, x)
_SOLVE_LEVEL1 = solve_level1
_SOLVE_LEVEL2 = solve_level2
_SOLVE_LEVEL3 = solve_level3


class _SolveNamespace:
    """Namespace holding the solve functions per level."""

    def Level1(self, func: Function, x: int) -> list[Step]:
        return _SOLVE_LEVEL1(func, x)

    def Level2(self, f: Function, g: Function, x: int) -> list[Step]:
        return _SOLVE_LEVEL2(f, g, x)

    def Level3(self, func: Function, y: int) -> list[Step]:
        return _SOLVE_LEVEL3(func, y)


solve = _SolveNamespace()


LEVELS: dict[int, str] = {
    1: "Evaluate a function",
    2: "Compose two functions",
    # 3: "Use an inverse function",  # commented out - defined below
}


def _nonzero(rng: random.Random, limit: int) -> int:
    """Return a non-zero integer between -limit and limit (inclusive)."""
    return rng.choice([-1, 1]) * rng.randint(1, limit)


def new_problem(level: int, rng: random.Random) -> dict:
    """Generate a random problem for the given level.

    The problem is returned as a dict suitable for solve().
    new_problem() never loops forever; it deterministically generates valid problems.
    """
    if level == 1:
        # Level 1: evaluate quadratic function at x_val
        a = rng.choice([2, 3, 4, 5])
        b = rng.choice([-3, -2, -1, 1, 2, 3])
        c = rng.choice([1, 2, 3, 4, 5])
        x_val = rng.choice([-2, -1, 1, 2])
        func = Function("quadratic", a, b, c)
        return {"func": func, "x": x_val}

    elif level == 2:
        # Level 2: compose f(g(x)) where f is linear, g is quadratic
        p = rng.choice([2, 3, 4, 5])
        q = rng.choice([-3, -2, -1, 1, 2, 3])
        r = rng.choice([1, 2, 3, 4])
        s = rng.choice([-2, -1, 1, 2])
        t = rng.choice([1, 2, 3])
        x_val = rng.choice([-2, -1, 1, 2])
        f = Function("linear", p, q)
        g = Function("quadratic", r, s, t)
        return {"f": f, "g": g, "x": x_val}

    elif level == 3:
        # Level 3: find f^-1(y) for linear f(x) = ax + b
        a = rng.choice([2, 3, 4, 5])  # avoid a=1 to keep it interesting
        b = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        # Choose y such that (y - b) / a is a whole number
        # y = a * k + b for some whole number k (the answer)
        k = rng.choice([1, 2, 3, 4, 5, 6, 7])  # answer is k
        y = a * k + b
        func = Function("linear", a, b)
        return {"func": func, "y": y}

    else:
        raise ValueError(f"Unknown level: {level}")
