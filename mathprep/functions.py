"""Function evaluation: problems, exact answers and solution steps."""

import random
from dataclasses import dataclass


def _format_terms(terms: list[tuple[int, str]], **fmt_kwargs) -> str:
    """Join terms with their signs into a string.

    Each term is (coefficient, format_string) where format_string contains {value}
    and optionally other keys provided in fmt_kwargs.
    The coefficient determines the sign and whether the term is shown.
    """
    parts = []
    for coeff, fmt in terms:
        if coeff == 0:
            continue
        value = fmt.format(value=abs(coeff), **fmt_kwargs)
        if not parts:
            if coeff < 0:
                parts.append(f"-{value}")
            else:
                parts.append(value)
        else:
            if coeff < 0:
                parts.append(f"- {value}")
            else:
                parts.append(f"+ {value}")
    return " ".join(parts) if parts else "0"


def _format_polynomial(a: int, b: int, c: int) -> str:
    """Write ax^2 + bx + c in textbook style, leaving out zeros and ones."""
    return _format_terms([
        (a, "{value}x^2" if abs(a) != 1 else "x^2"),
        (b, "{value}x" if abs(b) != 1 else "x"),
        (c, "{value}"),
    ])


def _format_evaluated(a: int, b: int, c: int, x: int) -> str:
    """Write the polynomial with x substituted, e.g., 2(2)^2 + 3(2) + 1."""
    return _format_terms([
        (a, "{value}({x})^2" if abs(a) != 1 else "({x})^2"),
        (b, "{value}({x})" if abs(b) != 1 else "({x})"),
        (c, "{value}"),
    ], x=x)


def _format_simplified(a: int, b: int, c: int, x: int) -> str:
    """Write the simplified expression after evaluating powers, e.g., 8 + 6 + 1."""
    x2 = x * x
    return _format_terms([
        (a * x2, "{value}"),
        (b * x, "{value}"),
        (c, "{value}"),
    ])


@dataclass(frozen=True)
class Polynomial:
    """Represent a polynomial ax^2 + bx + c."""

    a: int
    b: int
    c: int

    def __str__(self) -> str:
        return _format_polynomial(self.a, self.b, self.c)

    def evaluate(self, x: int) -> int:
        """Evaluate the polynomial at x."""
        return self.a * x * x + self.b * x + self.c


@dataclass(frozen=True)
class Evaluation:
    """Represent a function evaluation problem: f(x) = polynomial. Find f(x_value)."""

    f: Polynomial
    x: int

    def __str__(self) -> str:
        return f"f(x) = {self.f}. Find f({self.x})."

    def substituted(self) -> str:
        """Return the expression with x substituted, e.g., 2(2)^2 + 3(2) + 1."""
        return _format_evaluated(self.f.a, self.f.b, self.f.c, self.x)

    def simplified(self) -> str:
        """Return the simplified expression after evaluating powers, e.g., 8 + 6 + 1."""
        return _format_simplified(self.f.a, self.f.b, self.f.c, self.x)

    def answer(self) -> int:
        """Return the final numeric answer."""
        return self.f.evaluate(self.x)


@dataclass(frozen=True)
class Composition:
    """Represent a composition problem: f(g(x))."""

    f: Polynomial
    g: Polynomial
    x: int

    def __str__(self) -> str:
        return f"f(x) = {self.f}, g(x) = {self.g}. Find f(g({self.x}))."

    def inner_substituted(self) -> str:
        """Return g(x) with x substituted, e.g., (2)^2 - 3."""
        return _format_evaluated(self.g.a, self.g.b, self.g.c, self.x)

    def inner_evaluated(self) -> int:
        """Return g(x) evaluated numerically."""
        return self.g.evaluate(self.x)

    def outer_substituted(self) -> str:
        """Return f(y) with y substituted by inner value."""
        y = self.inner_evaluated()
        return _format_evaluated(self.f.a, self.f.b, self.f.c, y)

    def answer(self) -> int:
        """Return f(g(x)) evaluated numerically."""
        return self.f.evaluate(self.g.evaluate(self.x))

    """Represent a function evaluation problem: f(x) = polynomial. Find f(x_value)."""

    f: Polynomial
    x: int

    def __str__(self) -> str:
        return f"f(x) = {self.f}. Find f({self.x})."

    def substituted(self) -> str:
        """Return the expression with x substituted, e.g., 2(2)^2 + 3(2) + 1."""
        return _format_evaluated(self.f.a, self.f.b, self.f.c, self.x)

    def simplified(self) -> str:
        """Return the simplified expression after evaluating powers, e.g., 8 + 6 + 1."""
        return _format_simplified(self.f.a, self.f.b, self.f.c, self.x)

    def answer(self) -> int:
        """Return the final numeric answer."""
        return self.f.evaluate(self.x)


@dataclass(frozen=True)
class Step:
    instruction: str
    result: str


def solve(problem: Evaluation) -> list[Step]:
    """Solve a function evaluation problem, returning the ordered steps."""
    steps: list[Step] = []

    if isinstance(problem, Composition):
        # Step 1: Substitute x in g
        steps.append(Step(f"Start inside: substitute {problem.x} for x in g(x).", problem.inner_substituted()))

        # Step 2: Evaluate g(x)
        steps.append(Step("Work out g(x).", str(problem.inner_evaluated())))

        # Step 3: Substitute g(x) into f
        steps.append(Step(f"Substitute {problem.inner_evaluated()} for x in f(x).", problem.outer_substituted()))

        # Step 4: Evaluate f(g(x))
        steps.append(Step("Work out f(g(x)).", str(problem.answer())))

    else:
        # Original Evaluation logic
        
        steps.append(Step(f"Substitute {problem.x} for x.", problem.substituted()))

        # Step 2: Evaluate powers and products
        steps.append(Step("Work out the powers and products.", problem.simplified()))

        # Step 3: Final answer
        steps.append(Step("Add and subtract from left to right.", str(problem.answer())))

    return steps


LEVELS = {
    1: "Evaluate a function",
    2: "Compose two functions",

    1: "Evaluate a function",
    2: "Compose two functions",

    1: "Evaluate a function",
    2: "Compose two functions",

    1: "Evaluate a function",
}


def _nonzero(rng: random.Random, limit: int) -> int:
    """Return a non-zero integer between -limit and limit (inclusive)."""
    return rng.choice([-1, 1]) * rng.randint(1, limit)


def new_problem(level: int, rng: random.Random) -> Evaluation:
    """Generate a random evaluation problem.

    Every problem has an x^2 term (a != 0) and a linear term (b != 0).
    x is never 0.
    The answer is between -100 and 100.
    """
    if level != 1:
        raise ValueError(f"unknown level: {level}")

    while True:
        a = _nonzero(rng, 5)
        b = _nonzero(rng, 5)
        c = rng.randint(-5, 5)
        x = _nonzero(rng, 5)

        f = Polynomial(a, b, c)
        ans = f.evaluate(x)

        if -100 <= ans <= 100:
            return Evaluation(f, x)
