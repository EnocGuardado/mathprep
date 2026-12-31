"""Quadratic equations solved by factoring: problems, exact answers and solution steps."""

import random
from dataclasses import dataclass
from fractions import Fraction
from typing import Union

Number = int | Fraction


def _format_quadratic(a: int, b: int, c: int) -> str:
    """Write ax^2 + bx + c = 0 in textbook style, leaving out zeros and ones."""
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
    left = " ".join(parts) if parts else "0"
    return f"{left} = 0"


def _format_factor(a: int, b: int) -> str:
    """Write a factor (ax + b) in textbook style."""
    if a == 0:
        return str(b)
    if a == 1:
        x_part = "x"
    elif a == -1:
        x_part = "-x"
    else:
        x_part = f"{a}x"
    if b == 0:
        return x_part
    if b > 0:
        return f"({x_part} + {b})"
    else:
        return f"({x_part} - {abs(b)})"


def _format_factored(factors: list[tuple[int, int]]) -> str:
    """Write factored form as product of factors = 0."""
    factor_strs = [_format_factor(a, b) for a, b in factors]
    return "".join(factor_strs) + " = 0"


@dataclass(frozen=True)
class Quadratic:
    """Represent a quadratic equation ax^2 + bx + c = 0."""

    a: int
    b: int
    c: int

    def __post_init__(self):
        if self.a == 0:
            raise ValueError("quadratic coefficient a cannot be zero")

    def __str__(self) -> str:
        return _format_quadratic(self.a, self.b, self.c)

    def roots(self) -> tuple[Fraction, Fraction]:
        """Return the two roots as Fractions."""
        # ax^2 + bx + c = 0
        disc = self.b * self.b - 4 * self.a * self.c
        if disc < 0:
            raise ValueError("no real roots")
        sqrt_disc = int(disc**0.5)
        if sqrt_disc * sqrt_disc != disc:
            raise ValueError("roots are not rational")
        r1 = Fraction(-self.b + sqrt_disc, 2 * self.a)
        r2 = Fraction(-self.b - sqrt_disc, 2 * self.a)
        return (r1, r2) if r1 <= r2 else (r2, r1)

    def factor_pairs(self) -> list[tuple[int, int]]:
        """Return the factors as list of (a, b) for (ax + b)."""
        # Find integer factorization: a*x^2 + b*x + c = (px + q)(rx + s)
        # where p*r = a, q*s = c, p*s + q*r = b
        a, b, c = self.a, self.b, self.c

        # Special case: c == 0 -> x(ax + b) = 0
        if c == 0:
            # Return x first, then (ax + b) - matches root order (0, -b/a)
            return [(1, 0), (a, b)]

        # Get all factor pairs of a (positive factors matching sign of a)
        # We only use factor pairs where p*r = a exactly, not -a
        a_factors = []
        for p in range(1, abs(a) + 1):
            if a % p == 0:
                r = a // p
                a_factors.append((p, r))
                if p != r:
                    a_factors.append((r, p))

        # Get all factor pairs of c (including both signs)
        c_factors = []
        for q in range(1, abs(c) + 1):
            if c % q == 0:
                s = c // q
                c_factors.append((q, s))
                c_factors.append((-q, -s))
                if q != s:
                    c_factors.append((s, q))
                    c_factors.append((-s, -q))

        # Collect all valid factorizations
        valid = []
        for p, r in a_factors:
            for q, s in c_factors:
                if p * s + q * r == b:
                    valid.append([(p, q), (r, s)])

        if not valid:
            raise ValueError("cannot factor with integer coefficients")

        # Sort each factorization's factors by their root value (smaller root first)
        # Root for factor (p, q) is -q/p
        def root_value(f):
            pa, pb = f
            return -Fraction(pb, pa)

        for factors in valid:
            factors.sort(key=root_value)

        # Sort factorizations lexicographically and pick first
        valid.sort()
        return valid[0]


@dataclass(frozen=True)
class Step:
    instruction: str
    result: str


def solve(quadratic: Quadratic) -> list[Step]:
    """Solve a quadratic equation by factoring, returning the ordered steps.

    Raises:
        ValueError: If the equation cannot be factored with integer coefficients.
    """
    # Verify it can be factored
    try:
        factors = quadratic.factor_pairs()
    except ValueError:
        raise ValueError("equation cannot be factored with whole numbers")

    steps: list[Step] = []

    # Step 1: Factored form
    factored = _format_factored(factors)
    steps.append(Step("Factor the quadratic.", factored))

    # Step 2: Zero product property
    factor_strs = []
    for a, b in factors:
        if b == 0:
            factor_strs.append(_format_factor(a, 0))
        elif b > 0:
            factor_strs.append(f"{_format_factor(a, 0)} + {b}")
        else:
            factor_strs.append(f"{_format_factor(a, 0)} - {abs(b)}")
    zero_product = " = 0 or ".join(factor_strs) + " = 0"
    steps.append(Step("Set each factor equal to zero.", zero_product))

    # Step 3: Solutions
    roots = quadratic.roots()
    root_strs = []
    for r in roots:
        if r.denominator == 1:
            root_strs.append(f"x = {r.numerator}")
        else:
            root_strs.append(f"x = {r.numerator}/{r.denominator}")
    solutions = " or ".join(root_strs)
    steps.append(Step("Solve for x.", solutions))

    return steps


LEVELS = {
    1: "No constant term",
    2: "Leading coefficient 1",
    3: "Leading coefficient > 1",
}


def _nonzero(rng: random.Random, limit: int) -> int:
    """Return a non-zero integer between -limit and limit (inclusive)."""
    return rng.choice([-1, 1]) * rng.randint(1, limit)


def new_problem(level: int, rng: random.Random) -> Quadratic:
    """Generate a random quadratic that factors with integer coefficients.

    Each problem has two distinct solutions. Level 3 solutions may be fractions.
    """
    while True:
        if level == 1:
            # No constant: x^2 + bx = 0, roots are 0 and -b
            # Choose non-zero root r, then b = -r
            r = _nonzero(rng, 10)
            a = 1
            b = -r
            c = 0
        elif level == 2:
            # Leading coefficient 1: x^2 + bx + c = 0
            # Choose two distinct integer roots
            r1 = rng.randint(-10, 10)
            r2 = rng.randint(-10, 10)
            if r1 == r2:
                continue
            a = 1
            b = -(r1 + r2)
            c = r1 * r2
        else:  # level == 3
            # Leading coefficient > 1: ax^2 + bx + c = 0
            # Build from factors (px + q)(rx + s) where p*r = a > 1
            # Roots are -q/p and -s/r, which may be fractions
            p = _nonzero(rng, 5)
            r = _nonzero(rng, 5)
            a = p * r
            if a <= 1:
                continue  # want a > 1

            # Choose q and s such that roots are distinct
            # Roots: -q/p, -s/r
            # Need -q/p != -s/r => q*r != s*p
            max_qs = 10
            q = rng.randint(-max_qs, max_qs)
            s = rng.randint(-max_qs, max_qs)

            # Skip if roots would be equal
            if q * r == s * p:
                continue

            b = p * s + q * r
            c = q * s

            # Avoid equations where all coefficients share a common factor > 1
            # e.g., 2x^2 + 2x - 4 = 0 has common factor 2
            from math import gcd
            if gcd(gcd(abs(a), abs(b)), abs(c)) > 1:
                continue

        quad = Quadratic(a, b, c)

        # Verify it has two distinct rational roots
        try:
            roots = quad.roots()
            if roots[0] == roots[1]:
                continue
        except ValueError:
            continue

        # Verify it can be factored
        try:
            quad.factor_pairs()
        except ValueError:
            continue

        return quad