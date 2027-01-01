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
    """Represent a function composition problem: f(x), g(x) = polynomials. Find f(g(x_value))."""

    f: Polynomial
    g: Polynomial
    x: int

    def __str__(self) -> str:
        return f"f(x) = {self.f}, g(x) = {self.g}. Find f(g({self.x}))."

    def inner_substituted(self) -> str:
        """Return g(x) with x substituted, e.g., (2)^2 - 3."""
        return _format_evaluated(self.g.a, self.g.b, self.g.c, self.x)

    def inner_evaluated(self) -> int:
        """Return g(x) evaluated at x."""
        return self.g.evaluate(self.x)

    def outer_substituted(self) -> str:
        """Return f(y) with y = g(x) substituted."""
        y = self.inner_evaluated()
        return _format_evaluated(self.f.a, self.f.b, self.f.c, y)

    def answer(self) -> int:
        """Return f(g(x)) evaluated."""
        return self.f.evaluate(self.g.evaluate(self.x))


@dataclass(frozen=True)
class Inverse:
    """Represent an inverse function problem: f(x) = linear polynomial. Find f^-1(y)."""

    f: Polynomial
    y: int

    def __str__(self) -> str:
        return f"f(x) = {self.f}. Find f^-1({self.y})."


@dataclass(frozen=True)
class Step:
    """A single solution step: instruction text and the resulting expression."""
    instruction: str
    result: str


def solve(problem: Evaluation | Composition | Inverse) -> list[Step]:
    """Solve a problem (evaluation, composition or inverse), returning the ordered steps."""
    if isinstance(problem, Composition):
        y = problem.inner_evaluated()
        return [
            Step(
                f"Start inside: substitute {problem.x} for x in g(x).",
                f"g({problem.x}) = {problem.inner_substituted()}",
            ),
            Step(f"Work out g({problem.x}).", f"g({problem.x}) = {problem.inner_evaluated()}"),
            Step(
                f"Substitute {y} for x in f(x).",
                f"f({y}) = {problem.outer_substituted()}",
            ),
            Step(f"Work out f({y}).", str(problem.answer())),
        ]

    if isinstance(problem, Inverse):
        # f is linear: f(x) = b*x + c, find x such that f(x) = y
        # Equation: b*x + c = y
        b = problem.f.b
        c = problem.f.c
        y = problem.y

        steps = []

        # Step 1: Write the equation
        eq_left = _format_terms([
            (b, "{value}x" if abs(b) != 1 else "x"),
            (c, "{value}"),
        ])
        steps.append(Step(
            f"f^-1({y}) is the x for which f(x) = {y}. Write that equation.",
            f"{eq_left} = {y}"
        ))

        # Step 2: Add/subtract c from both sides
        # b*x + c = y -> b*x = y - c
        rhs = y - c
        if c > 0:
            op = f"Subtract {c} from both sides."
        else:
            op = f"Add {abs(c)} to both sides."
        eq_left = _format_terms([
            (b, "{value}x" if abs(b) != 1 else "x"),
        ])
        steps.append(Step(
            op,
            f"{eq_left} = {rhs}"
        ))

        # Step 3: Divide both sides by b
        x = rhs // b  # should divide evenly
        if b > 0:
            op = f"Divide both sides by {b}."
        else:
            op = f"Divide both sides by {b}."
        steps.append(Step(
            op,
            f"x = {x}"
        ))

        return steps

    # Evaluation
    return [
        Step(f"Substitute {problem.x} for x.", problem.substituted()),
        Step("Work out the powers and products.", problem.simplified()),
        Step("Add and subtract from left to right.", str(problem.answer())),
    ]


LEVELS = {
    1: "Evaluate a function",
    2: "Compose two functions",
    3: "Use an inverse function",
}


def _nonzero(rng: random.Random, limit: int) -> int:
    """Return a non-zero integer between -limit and limit (inclusive)."""
    return rng.choice([-1, 1]) * rng.randint(1, limit)


def new_problem(level: int, rng: random.Random) -> Evaluation | Composition | Inverse:
    """Generate a random evaluation, composition or inverse problem.

    Level 1: Evaluate a quadratic function at a non-zero x.
    Level 2: Compose a linear function with a quadratic function at a non-zero x.
             g may have no x term.
    Level 3: Use an inverse function. f is linear, the number in front of x is not
             0, 1 or -1, the number after it is not 0, and the answer is a whole
             number from -10 to 10. Choose the answer first and work out y from it.
    """
    if level == 1:
        while True:
            a = _nonzero(rng, 5)
            b = _nonzero(rng, 5)
            c = rng.randint(-5, 5)
            x = _nonzero(rng, 5)

            f = Polynomial(a, b, c)
            ans = f.evaluate(x)

            if -100 <= ans <= 100:
                return Evaluation(f, x)

    if level == 2:
        while True:
            ag = _nonzero(rng, 5)
            bg = rng.randint(-5, 5)
            cg = rng.randint(-5, 5)
            bf = _nonzero(rng, 5)
            cff = rng.randint(-5, 5)
            x = _nonzero(rng, 5)

            g = Polynomial(ag, bg, cg)
            f = Polynomial(0, bf, cff)

            gx = g.evaluate(x)
            fgx = f.evaluate(gx)

            if not (-100 <= gx <= 100):
                continue
            if not (-100 <= fgx <= 100):
                continue

            return Composition(f, g, x)

    if level == 3:
        while True:
            # Choose answer x first, whole number from -10 to 10
            x = rng.randint(-10, 10)
            # b is not 0, 1, or -1
            b = rng.choice([i for i in range(-5, 6) if i not in (0, 1, -1)])
            # c is not 0
            c = rng.choice([i for i in range(-5, 6) if i != 0])

            f = Polynomial(0, b, c)
            # y = f(x) = b*x + c
            y = f.evaluate(x)

            # y must be from -10 to 10
            if -10 <= y <= 10:
                return Inverse(f, y)

    raise ValueError(f"Unknown level: {level}")
