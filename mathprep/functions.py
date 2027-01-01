"""Function evaluation: problems, exact answers and solution steps."""

import random
from dataclasses import dataclass


def _format_polynomial(a: int, b: int, c: int) -> str:
    """Write ax^2 + bx + c in textbook style, leaving out zeros and ones."""
    parts = []
    # x^2 term
    if a != 0:
        if a == 1:
            parts.append("x^2")
        elif a == -1:
            parts.append("-x^2")
        else:
            parts.append(f"{a}x^2")
    # x term
    if b != 0:
        if b == 1:
            term = "x"
        elif b == -1:
            term = "-x"
        else:
            term = f"{b}x"
        if parts:
            if b > 0:
                parts.append(f"+ {term}")
            else:
                parts.append(f"- {term.lstrip('-')}")
        else:
            parts.append(term)
    # constant term
    if c != 0:
        if parts:
            if c > 0:
                parts.append(f"+ {c}")
            else:
                parts.append(f"- {abs(c)}")
        else:
            parts.append(str(c))
    return " ".join(parts) if parts else "0"


def _format_evaluated(a: int, b: int, c: int, x: int) -> str:
    """Write the polynomial with x substituted, e.g., 2(2)^2 + 3(2) + 1."""
    parts = []
    # x^2 term
    if a != 0:
        if a == 1:
            parts.append(f"({x})^2")
        elif a == -1:
            parts.append(f"-({x})^2")
        else:
            parts.append(f"{a}({x})^2")
    # x term
    if b != 0:
        if b == 1:
            term = f"({x})"
        elif b == -1:
            term = f"-({x})"
        else:
            term = f"{b}({x})"
        if parts:
            if b > 0:
                parts.append(f"+ {term}")
            else:
                parts.append(f"- {term.lstrip('-')}")
        else:
            parts.append(term)
    # constant term
    if c != 0:
        if parts:
            if c > 0:
                parts.append(f"+ {c}")
            else:
                parts.append(f"- {abs(c)}")
        else:
            parts.append(str(c))
    return " ".join(parts) if parts else "0"


def _format_simplified(a: int, b: int, c: int, x: int) -> str:
    """Write the simplified expression after evaluating powers, e.g., 8 + 6 + 1."""
    x2 = x * x
    parts = []
    # x^2 term
    if a != 0:
        val = a * x2
        if a == 1:
            parts.append(str(val))
        elif a == -1:
            parts.append(f"-{abs(val)}")
        else:
            parts.append(str(val))
    # x term
    if b != 0:
        val = b * x
        if b == 1:
            term = str(val)
        elif b == -1:
            term = f"-{abs(val)}"
        else:
            term = str(val)
        if parts:
            if val >= 0:
                parts.append(f"+ {term}")
            else:
                parts.append(f"- {abs(val)}")
        else:
            parts.append(term)
    # constant term
    if c != 0:
        if parts:
            if c > 0:
                parts.append(f"+ {c}")
            else:
                parts.append(f"- {abs(c)}")
        else:
            parts.append(str(c))
    return " ".join(parts) if parts else "0"


@dataclass(frozen=True)
class Polynomial:
    """Represent a polynomial ax^2 + bx + c."""

    a: int
    b: int
    c: int

    def __post_init__(self):
        if not isinstance(self.a, int) or not isinstance(self.b, int) or not isinstance(self.c, int):
            raise ValueError("coefficients must be whole numbers")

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
class Step:
    instruction: str
    result: str


def solve(problem: Evaluation) -> list[Step]:
    """Solve a function evaluation problem, returning the ordered steps."""
    steps: list[Step] = []

    # Step 1: Substitute x
    steps.append(Step("Substitute x.", problem.substituted()))

    # Step 2: Evaluate powers
    steps.append(Step("Evaluate powers.", problem.simplified()))

    # Step 3: Final answer
    steps.append(Step("Add.", str(problem.answer())))

    return steps


LEVELS = {
    1: "Evaluate a function",
}


def _nonzero(rng: random.Random, limit: int) -> int:
    """Return a non-zero integer between -limit and limit (inclusive)."""
    return rng.choice([-1, 1]) * rng.randint(1, limit)


def new_problem(level: int, rng: random.Random) -> Evaluation:
    """Generate a random evaluation problem.

    Every problem has an x^2 term (a != 0).
    The answer is between -100 and 100.
    """
    if level != 1:
        raise ValueError(f"unknown level: {level}")

    while True:
        # a != 0 for quadratic term
        a = _nonzero(rng, 5)
        b = rng.randint(-5, 5)
        c = rng.randint(-5, 5)
        x = rng.randint(-5, 5)

        f = Polynomial(a, b, c)
        ans = f.evaluate(x)

        if -100 <= ans <= 100:
            return Evaluation(f, x)
