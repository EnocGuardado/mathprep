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


@dataclass(frozen=True)
class Step:
    instruction: str
    result: Equation


def _remove(term: str, value: Number) -> str:
    return f"Subtract {term} from both sides." if value > 0 else f"Add {term} to both sides."


def solve(equation: Equation) -> list[Step]:
    """Solve for x, moving x to the left and numbers to the right."""
    a, b, c, d = equation.a, equation.b, equation.c, equation.d
    if a == c:
        raise ValueError("needs exactly one solution")
    steps = []
    if c:
        a -= c
        steps.append(Step(_remove(_side(abs(c), 0), c), Equation(a, b, 0, d)))
    if b:
        d -= b
        steps.append(Step(_remove(str(abs(b)), b), Equation(a, 0, 0, d)))
    if a != 1:
        steps.append(Step(f"Divide both sides by {a}.", Equation(1, 0, 0, Fraction(d) / a)))
    return steps
