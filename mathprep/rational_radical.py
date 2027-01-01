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


def solve(problem: Rational) -> list[Step]:
    """Solve a rational equation, returning the ordered steps."""
    # Step 1: Multiply both sides by (x + b)
    if problem.b >= 0:
        denom_str = f"x + {problem.b}"
    else:
        denom_str = f"x - {abs(problem.b)}"
    step1_instr = f"Multiply both sides by {denom_str}."
    step1_result = f"{problem.a} = {problem.c}({denom_str})"

    # Step 2: Divide both sides by c
    step2_instr = f"Divide both sides by {problem.c}."
    # a/c could be negative
    div_result = problem.a // problem.c
    step2_result = f"{div_result} = {denom_str}"

    # Step 3: Add/subtract b to isolate x
    if problem.b > 0:
        step3_instr = f"Subtract {problem.b} from both sides."
        step3_result = f"x = {div_result - problem.b}"
    elif problem.b < 0:
        step3_instr = f"Add {abs(problem.b)} to both sides."
        step3_result = f"x = {div_result - problem.b}"
    else:
        step3_instr = ""
        step3_result = f"x = {div_result}"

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
}


def new_problem(level: int, rng: random.Random) -> Rational:
    """Generate a random rational equation problem.

    Level 1: a/(x + b) = c with one whole number as the answer.
    - Choose answer x first (whole number from -10 to 10)
    - b from -10 to 10, not 0
    - c from -5 to 5, not 0, 1, or -1
    - Compute a = c * (x + b)
    - Denominator is never 0 at the answer (x + b != 0)
    """
    if level == 1:
        while True:
            x = rng.randint(-10, 10)
            b = _nonzero(rng, 10)
            c = _nonzero_not_one(rng, 5)

            # Check that denominator is not zero at the answer
            if x + b == 0:
                continue

            a = c * (x + b)

            # Check the answer is correct
            if a // c - b == x:
                return Rational(a, b, c)

    raise ValueError(f"Unknown level: {level}")
