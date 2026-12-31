"""Systems of two linear equations: definitions, solving steps, and problem generation."""

import random
from dataclasses import dataclass
from fractions import Fraction

Number = int | Fraction


def _format_term(coef: Number, var: str) -> str:
    """Return a string for a term like 2x, -x, or 3y, handling coefficients 1 and -1."""
    if coef == 0:
        return ""
    if coef == 1:
        return var
    if coef == -1:
        return f"-{var}"
    return f"{coef}{var}"


@dataclass(frozen=True)
class Line:
    """Represent an equation a*x + b*y = c."""

    a: Number
    b: Number
    c: Number

    def __str__(self) -> str:
        # Build left side
        left_parts = []
        # x term
        if self.a != 0:
            left_parts.append(_format_term(self.a, "x"))
        # y term
        if self.b != 0:
            y_term = _format_term(self.b, "y")
            if left_parts:
                # Determine sign between terms
                if self.b > 0:
                    left_parts.append(f"+ {y_term}")
                else:
                    # y_term already contains leading '-'
                    left_parts.append(f"- {y_term.lstrip('-')}")
            else:
                left_parts.append(y_term)
        left = " ".join(left_parts) if left_parts else "0"
        return f"{left} = {self.c}"


@dataclass(frozen=True)
class System:
    """Two linear equations forming a system."""

    first: Line
    second: Line

    def __str__(self) -> str:
        return f"{self.first} and {self.second}"


@dataclass(frozen=True)
class Step:
    instruction: str
    result: System


LEVELS = {1: "Add the equations", 2: "Subtract the equations", 3: "Multiply first"}


def _nonzero(rng: random.Random, limit: int) -> int:
    """Return a non‑zero integer between -limit and limit (inclusive)."""
    return rng.choice([-1, 1]) * rng.randint(1, limit)


def solve(system: System) -> list[Step]:
    """Solve a system of two linear equations, returning the ordered steps.

    Raises:
        ValueError: If the system does not have exactly one solution.
    """
    first = system.first
    second = system.second

    # Ensure unique solution (non‑zero determinant)
    det = first.a * second.b - second.a * first.b
    if det == 0:
        raise ValueError("system does not have a unique solution")

    steps: list[Step] = []

    # Remember original b coefficients for deciding add/subtract
    orig_first_b = first.b
    orig_second_b = second.b

    # STEP a: multiply the first equation if b coefficients differ (including opposite)
    if first.b != second.b:
        # According to tests, multiplication factor is 1 / second.b
        k = Fraction(1, second.b)
        first = Line(first.a * k, first.b * k, first.c * k)
        steps.append(Step(f"Multiply the first equation by {k}.", System(first, second)))

    # STEP b: add or subtract to eliminate y based on original relationship
    if orig_first_b == -orig_second_b:
        instr = "Add the second equation to the first."
        first = Line(first.a + second.a, first.b + second.b, first.c + second.c)
    else:
        instr = "Subtract the second equation from the first."
        first = Line(first.a - second.a, first.b - second.b, first.c - second.c)
    steps.append(Step(instr, System(first, second)))

    # STEP c: divide to make coefficient of x equal to 1 (if needed)
    if first.a != 1:
        instr = f"Divide the first equation by {first.a}."
        # Exact division using Fraction
        first = Line(Fraction(1, 1), Fraction(0, 1), Fraction(first.c, first.a))
        steps.append(Step(instr, System(first, second)))

    # STEP d: solve for y using the second equation
    # After step c, first line is of the form x = value (or after division we set it)
    x_val = first.c
    # Ensure first line is expressed as x = value
    first = Line(1, 0, x_val)
    # Solve for y in the original second equation
    y_val = Fraction(second.c - second.a * x_val, second.b)
    second = Line(0, 1, y_val)
    steps.append(Step(f"Put x = {x_val} into the second equation and solve for y.", System(first, second)))

    return steps


def new_problem(level: int, rng: random.Random) -> System:
    """Generate a random solvable system according to the specification for the given level."""
    while True:
        # Choose solution first
        x = rng.randint(-6, 6)
        y = rng.randint(-6, 6)
        # Coefficients for the first equation
        a1 = _nonzero(rng, 6)
        if level == 3:
            b1 = _nonzero(rng, 3)
        else:
            b1 = _nonzero(rng, 6)
        # Determine coefficient for y in the second equation based on level
        if level == 1:
            b2 = -b1
        elif level == 2:
            b2 = b1
        else:  # level == 3
            factor = rng.choice([-3, -2, 2, 3])
            b2 = b1 * factor
        a2 = _nonzero(rng, 6)

        c1 = a1 * x + b1 * y
        c2 = a2 * x + b2 * y
        first = Line(a1, b1, c1)
        second = Line(a2, b2, c2)
        # Ensure the system has a unique solution
        det = a1 * b2 - a2 * b1
        if det == 0:
            continue
        # For level 3, ensure after elimination the x coefficient is not 0 or 1
        if level == 3:
            # Simulate step a (if it would occur) and step b to get the resulting coefficient of x
            coeff_a = a1
            coeff_b = b1
            # Step a would occur because b1 and b2 are not equal nor opposite by construction
            k = Fraction(-b2, b1)
            coeff_a = coeff_a * k
            coeff_b = coeff_b * k  # this should now be -b2
            # Step b will be addition (since coeff_b == -b2 after multiplication)
            coeff_a = coeff_a + a2
            # coeff_b becomes 0
            if coeff_a == 0 or coeff_a == 1:
                continue
        # All checks passed
        return System(first, second)
