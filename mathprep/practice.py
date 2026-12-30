"""Check answers and reveal help one step at a time."""

import re
from fractions import Fraction

from .linear import Equation, solve
from .inequalities import Inequality, solve as solve_inequality

_ANSWER = re.compile(r"(?:x=)?([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+))", re.ASCII | re.IGNORECASE)

_INEQUALITY = re.compile(
    r"(?:x\s*([<>]=?|[≤≥])\s*([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+))|"
    r"([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+))\s*([<>]=?|[≤≥])\s*x)",
    re.ASCII | re.IGNORECASE,
)


def parse_answer(text: str) -> Fraction:
    """Read a whole number, decimal or fraction, with or without "x ="."""
    match = _ANSWER.fullmatch("".join(text.split()).replace("\u2212", "-"))
    if not match:
        raise ValueError("Type a number, such as 4, -1.5 or 3/2.")
    return Fraction(match[1])


def parse_inequality(text: str) -> tuple[str, Fraction]:
    """Read an inequality like "x > -4" or "-4 < x", returning (sign, number)."""
    cleaned = "".join(text.split()).replace("\u2212", "-")
    match = _INEQUALITY.fullmatch(cleaned)
    if not match:
        raise ValueError("Type an inequality, such as x > 4 or x <= -3/2.")
    
    sign_normalize = {"≤": "<=", "≥": ">="}
    if match.group(1) is not None:
        sign = sign_normalize.get(match.group(1), match.group(1))
        number_str = match.group(2)
    else:
        number_str = match.group(3)
        raw_sign = sign_normalize.get(match.group(4), match.group(4))
        # Reverse sign if number is on the left, e.g. "-4 < x" means "x > -4"
        reverse_map = {"<": ">", ">": "<", "<=": ">=", ">=": "<="}
        sign = reverse_map[raw_sign]
        
    return sign, Fraction(number_str)


class Practice:
    """One problem, and how much of its solution has been shown."""

    def __init__(self, problem: Equation | Inequality) -> None:
        self.problem = problem
        if isinstance(problem, Inequality):
            self._steps = solve_inequality(problem)
        else:
            self._steps = solve(problem)
        self._shown = 0

    @property
    def solution_shown(self) -> bool:
        return self._shown > len(self._steps)

    def is_correct(self, text: str) -> bool:
        if isinstance(self.problem, Inequality):
            try:
                sign, number = parse_inequality(text)
            except ValueError:
                return False
            expected = self._steps[-1].result
            return sign == expected.sign and number == expected.d
        return parse_answer(text) == self._steps[-1].result.d

    def next_help(self) -> str:
        """Hint at the first step, then show each result with the step after it."""
        position = min(self._shown, len(self._steps))
        self._shown = position + 1
        if position == 0:
            return f"Hint: {self._steps[0].instruction}"
        result = f"That gives {self._steps[position - 1].result}."
        if position == len(self._steps):
            return result
        return f"{result} Next: {self._steps[position].instruction}"
