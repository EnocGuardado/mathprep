"""Linear equations in one variable: problems, exact answers and solution steps."""

from dataclasses import dataclass
from fractions import Fraction

Number = int | Fraction


def _side(coefficient: Number, constant: Number) -> str:
    """Write coefficient*x + constant, leaving out zeros and ones."""
    if coefficient == 0:
        return str(constant)
    x = {1: "x", -1: "-x"}.get(coefficient, f"{coefficient}x")
    if constant == 0:
        return x
    return f"{x} {'+' if constant > 0 else '-'} {abs(constant)}"


@dataclass(frozen=True)
class Equation:
    """a*x + b = c*x + d"""

    a: Number
    b: Number
    c: Number
    d: Number

    def __str__(self) -> str:
        return f"{_side(self.a, self.b)} = {_side(self.c, self.d)}"
