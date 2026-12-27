"""Check answers and reveal help one step at a time."""

import re
from fractions import Fraction

from .linear import Equation, solve

_ANSWER = re.compile(r"(?:x=)?([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+))", re.ASCII | re.IGNORECASE)


def parse_answer(text: str) -> Fraction:
    """Read a whole number, decimal or fraction, with or without "x ="."""
    match = _ANSWER.fullmatch("".join(text.split()).replace("\u2212", "-"))
    if not match:
        raise ValueError("Type a number, such as 4, -1.5 or 3/2.")
    return Fraction(match[1])


class Practice:
    """One problem, and how much of its solution has been shown."""

    def __init__(self, problem: Equation) -> None:
        self.problem = problem
        self._steps = solve(problem)
        self._shown = 0

    @property
    def solution_shown(self) -> bool:
        return self._shown > len(self._steps)

    def is_correct(self, text: str) -> bool:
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
