"""Rational and radical equations: problems, exact answers and solution steps."""

import random
from dataclasses import dataclass

from mathprep.functions import Polynomial, Step


@dataclass(frozen=True)
class Rational:
    """Represent a rational equation a/(x + b) = c."""

    a: int
    b: int
    c: int

    def __post_init__(self):
        if self.b == 0:
            raise ValueError("b cannot be zero")
        if self.c == 0:
            raise ValueError("c cannot be zero")

    def __str__(self) -> str:
        denom = str(Polynomial(0, 1, self.b))
        return f"{self.a}/({denom}) = {self.c}"

    def answer(self) -> int:
        """Return the solution x = a/c - b."""
        return self.a // self.c - self.b


@dataclass(frozen=True)
class Radical:
    """Represent a radical equation sqrt(a*x + b) = c."""

    a: int
    b: int
    c: int

    def __post_init__(self):
        if self.a == 0:
            raise ValueError("a cannot be zero")
        if self.b == 0:
            raise ValueError("b cannot be zero")
        if self.c < 0:
            raise ValueError("c cannot be negative")

    def __str__(self) -> str:
        poly = Polynomial(0, self.a, self.b)
        return f"sqrt({poly}) = {self.c}"

    def answer(self) -> int:
        """Return the solution x = (c^2 - b) / a."""
        return (self.c * self.c - self.b) // self.a


def _format_add_subtract(b: int) -> str:
    """Return the instruction for adding or subtracting b from both sides."""
    if b > 0:
        return f"Subtract {b} from both sides."
    else:
        return f"Add {abs(b)} to both sides."


def solve(problem: Rational | Radical) -> list[Step]:
    """Solve a rational or radical equation, returning the ordered steps."""
    if isinstance(problem, Rational):
        denom_str = str(Polynomial(0, 1, problem.b))

        # Step 1: Multiply both sides by (x + b)
        step1_instr = f"Multiply both sides by {denom_str}."
        step1_result = f"{problem.a} = {problem.c}({denom_str})"

        # Step 2: Divide both sides by c
        step2_instr = f"Divide both sides by {problem.c}."
        div_result = problem.a // problem.c
        step2_result = f"{div_result} = {denom_str}"

        # Step 3: Add/subtract b to isolate x
        step3_instr = _format_add_subtract(problem.b)
        step3_result = f"x = {problem.answer()}"

        return [
            Step(step1_instr, step1_result),
            Step(step2_instr, step2_result),
            Step(step3_instr, step3_result),
        ]

    # Radical
    poly = Polynomial(0, problem.a, problem.b)
    c_squared = problem.c * problem.c

    # Step 1: Square both sides
    step1_instr = "Square both sides."
    step1_result = f"{poly} = {c_squared}"

    # Step 2: Add/subtract b
    step2_instr = _format_add_subtract(problem.b)
    step2_result = f"{problem.a}x = {c_squared - problem.b}"

    # Step 3: Divide by a
    step3_instr = f"Divide both sides by {problem.a}."
    step3_result = f"x = {problem.answer()}"

    return [
        Step(step1_instr, step1_result),
        Step(step2_instr, step2_result),
        Step(step3_instr, step3_result),
    ]


def _nonzero(rng: random.Random, limit: int) -> int:
    """Return a non-zero integer between -limit and limit (inclusive)."""
    return rng.choice([-1, 1]) * rng.randint(1, limit)


def _nonzero_not_one(rng: random.Random, limit: int) -> int:
    """Return a non-zero integer between -limit and limit, excluding 1 and -1."""
    choices = [i for i in range(-limit, limit + 1) if i not in (0, 1, -1)]
    return rng.choice(choices)


LEVELS = {
    1: "x in the denominator",
    2: "x under a square root",
}


def new_problem(level: int, rng: random.Random) -> Rational | Radical:
    """Generate a random rational or radical equation problem.

    Level 1: a/(x + b) = c with one whole number as the answer.
    - Choose answer x first (whole number from -10 to 10)
    - b from -10 to 10, not 0
    - c from -5 to 5, not 0, 1, or -1
    - Compute a = c * (x + b)
    - Denominator is never 0 at the answer (x + b != 0)

    Level 2: sqrt(a*x + b) = c with one whole number as the answer.
    - Choose answer x first (whole number from -10 to 10)
    - a from -5 to 5, not 0, 1, or -1
    - c from 1 to 9
    - Compute b = c^2 - a*x
    - b must be from -20 to 20 and not 0
    """
    if level == 1:
        while True:
            x = rng.randint(-10, 10)
            b = _nonzero(rng, 10)
            c = _nonzero_not_one(rng, 5)

            if x + b == 0:
                continue

            a = c * (x + b)
            return Rational(a, b, c)

    if level == 2:
        while True:
            x = rng.randint(-10, 10)
            a = _nonzero_not_one(rng, 5)
            c = rng.randint(1, 9)

            b = c * c - a * x

            if b == 0:
                continue
            if not (-20 <= b <= 20):
                continue

            return Radical(a, b, c)

    raise ValueError(f"Unknown level: {level}")
