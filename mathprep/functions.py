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

    def inner_substituted_labeled(self) -> str:
        """Return g(x) with x substituted and labeled, e.g., g(2) = (2)^2 - 3."""
        return f"g({self.x}) = {self.inner_substituted()}"

    def inner_evaluated(self) -> int:
        """Return g(x) evaluated numerically."""
        return self.g.evaluate(self.x)

    def inner_evaluated_labeled(self) -> str:
        """Return g(x) evaluated numerically and labeled, e.g., g(2) = 1."""
        return f"g({self.x}) = {self.inner_evaluated()}"

    def outer_substituted(self) -> str:
        """Return f(y) with y substituted by inner value."""
        y = self.inner_evaluated()
        return _format_evaluated(self.f.a, self.f.b, self.f.c, y)

    def outer_substituted_labeled(self) -> str:
        """Return f(y) with y substituted by inner value and labeled, e.g., f(1) = 2(1) + 1."""
        y = self.inner_evaluated()
        return f"f({y}) = {self.outer_substituted()}"

    def answer(self) -> int:
        """Return f(g(x)) evaluated numerically."""
        return self.f.evaluate(self.g.evaluate(self.x))

    def answer_labeled(self) -> str:
        """Return the final answer labeled, e.g., f(1) = 3."""
        y = self.inner_evaluated()
        return f"f({y}) = {self.answer()}"


@dataclass(frozen=True)
class Step:
    instruction: str
    result: str


def solve(problem: Evaluation | Composition) -> list[Step]:
    """Solve a function evaluation or composition problem, returning the ordered steps."""
    steps: list[Step] = []

    if isinstance(problem, Composition):
        # Step 1: Substitute x in g
        steps.append(
            Step(
                f"Start inside: substitute {problem.x} for x in g(x).",
                problem.inner_substituted_labeled(),
            )
        )

        # Step 2: Evaluate g(x)
        steps.append(Step("Work out g(x).", problem.inner_evaluated_labeled()))

        # Step 3: Substitute g(x) into f
        y = problem.inner_evaluated()
        steps.append(
            Step(
                f"Substitute {y} for x in f(x).",
                problem.outer_substituted_labeled(),
            )
        )

        # Step 4: Evaluate f(g(x))
        steps.append(Step(f"Work out f({y}).", problem.answer_labeled()))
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
}


def _nonzero(rng: random.Random, limit: int) -> int:
    """Return a non-zero integer between -limit and limit (inclusive)."""
    return rng.choice([-1, 1]) * rng.randint(1, limit)


def new_problem(level: int, rng: random.Random):
    """Generate a random problem.

    Level 1: evaluate a function f(x) at a given x.
    Level 2: compose two functions f(g(x)) and evaluate.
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
        # f is linear (0*x^2 + b*x + c), g has an x^2 term (a_g != 0)
        # x is never 0, g(x) and answer are between -100 and 100
        while True:
            # g has an x^2 term, so g.a != 0
            ag = _nonzero(rng, 5)  # non-zero, will be x^2 term
            bg = rng.randint(-5, 5)
            cg = rng.randint(-5, 5)
            # f is linear: f(x) = b_f * x + c_f  (a=0, no x^2 term)
            bf = _nonzero(rng, 5)  # non-zero linear coefficient
            cff = rng.randint(-5, 5)
            x = _nonzero(rng, 5)

            g = Polynomial(ag, bg, cg)
            f = Polynomial(0, bf, cff)  # linear: 0*x^2 + bf*x + cff

            # Evaluate g(x) first, then f(g(x))
            gx = g.evaluate(x)
            fgx = f.evaluate(gx)

            # Check limits: g(x) and answer between -100 and 100
            if not (-100 <= gx <= 100):
                continue
            if not (-100 <= fgx <= 100):
                continue

            # Ensure g has an x^2 term (ag != 0 already) and f is linear (a=0)
            # Ensure x is never 0 (already)
            # Ensure between -100 and 100 for g(x) and answer (checked above)

            return Composition(f, g, x)


if __name__ == "__main__":
    import random
    # Quick smoke test
    rng = random.Random(0)
    p1 = new_problem(1, rng)
    print("Level 1:", p1)
    p2 = new_problem(2, rng)
    print("Level 2:", p2)
    print("Solve level 2:")
    for s in solve(p2):
        print(f"  {s.instruction} {s.result}")
