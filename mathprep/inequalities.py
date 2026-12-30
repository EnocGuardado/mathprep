"""Linear inequalities in one variable: problems, exact answers and solution steps.

This module mirrors ``mathprep.linear`` but adds a relational sign.
"""

import random
from dataclasses import dataclass
from fractions import Fraction

from .linear import Step, _remove, _side, _nonzero

Number = int | Fraction


@dataclass(frozen=True)
class Inequality:
    """Represent an inequality of the form ``a*x + b sign c*x + d``.

    ``sign`` must be one of "<", ">", "<=", ">=".
    """

    a: Number
    b: Number
    c: Number
    d: Number
    sign: str

    def __str__(self) -> str:
        return f"{_side(self.a, self.b)} {self.sign} {_side(self.c, self.d)}"


def _reverse(sign: str) -> str:
    """Return the opposite inequality sign when multiplying/dividing by a negative.

    "<" ↔ ">", "<=" ↔ ">=".
    """
    mapping = {"<": ">", ">": "<", "<=": ">=", ">=": "<="}
    return mapping[sign]


def solve(inequality: Inequality) -> list[Step]:
    """Solve for ``x`` in an inequality.

    The steps mirror those in :func:`mathprep.linear.solve`:

    1. Move all ``x`` terms to the left (or, if the left coefficient is
       negative and there is no ``c`` term, move the ``x`` term to the right
       first).
    2. Move all constant terms to the right (or left, depending on the
       previous step).
    3. Divide by the original coefficient of ``x``.  Dividing by a negative
       number reverses the inequality sign, and the instruction explicitly
       mentions this.
    """
    a, b, c, d, sign = (
        inequality.a,
        inequality.b,
        inequality.c,
        inequality.d,
        inequality.sign,
    )
    if a == c:
        raise ValueError("needs exactly one solution")
    steps: list[Step] = []
    original_a = a
    # 1. Move x terms to the left (or to the right if a is negative and c == 0 and sign is strict).
    if c:
        moved_c = c
        a -= moved_c
        # After moving x terms from right to left, there is no longer a c term.
        c = 0
        steps.append(
            Step(
                _remove(_side(abs(moved_c), 0), moved_c),
                Inequality(a, b, 0, d, sign),
            )
        )
    elif a < 0 and sign in ("<", ">"):
        # Add -a*x to both sides to move the term to the right (only for strict inequalities).
        steps.append(
            Step(
                _remove(_side(abs(a), 0), a),
                Inequality(0, b, -a, d, sign),
            )
        )
        a = 0
        c = -original_a
    # 2. Move constant terms to the right (or left after the previous step).
    if b:
        d -= b
        steps.append(
            Step(
                _remove(str(abs(b)), b),
                Inequality(a, 0, c, d, sign),
            )
        )
    # 3. Divide by the original coefficient of x.
    if original_a != 1:
        new_sign = sign
        instr = f"Divide both sides by {original_a}."
        if original_a < 0:
            new_sign = _reverse(sign)
            instr = f"Divide both sides by {original_a}, reversing the inequality sign."
        steps.append(
            Step(
                instr,
                Inequality(1, 0, 0, Fraction(d) / original_a, new_sign),
            )
        )
    return steps


LEVELS = {1: "One step", 2: "Two steps", 3: "x on both sides"}


def new_problem(level: int, rng: random.Random) -> Inequality:
    """Create a random inequality problem.

    The answer ``x`` is chosen first, then the inequality is built around it.
    The relational sign is chosen at random.
    """
    x = rng.randint(-10, 10)
    b = _nonzero(rng, 12)
    sign = rng.choice(["<", ">", "<=", ">="])
    a = 1 if level == 1 else rng.choice([-1, 1]) * rng.randint(2, 9)
    c = 0
    if level == 3:
        c = rng.choice([n for n in range(-9, 10) if n not in (0, -a)])
    # Build the inequality similarly to ``linear.new_problem``.
    # The right‑hand constant is chosen so that the original equation
    # ``a*x + b = c*x + d`` would hold for the selected ``x``.
    d = a * x + b
    return Inequality(a + c, b, c, d, sign)
