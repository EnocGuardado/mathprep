"""Check answers and reveal help one step at a time."""

import re
from fractions import Fraction

from .linear import Equation, solve
from .inequalities import Inequality, solve as solve_inequality
from .systems import System, solve as solve_system

_ANSWER = re.compile(r"(?:x=)?([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+))", re.ASCII | re.IGNORECASE)

_INEQUALITY = re.compile(
    r"(?:x\s*([<>]=?|[≤≥])\s*([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+))|"
    r"([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+))\s*([<>]=?|[≤≥])\s*x)",
    re.ASCII | re.IGNORECASE,
)

# Match x and y values in any order, with various separators
# Supports: "x = 3, y = 2", "y = 2, x = 3", "x=3 and y=2", "(3, 2)", etc.
_SYSTEM = re.compile(
    r"""
    ^(?:
        # Format: x=..., y=... or y=..., x=... with various separators
        (?:
            (?:x\s*=\s*([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+)))\s*[,;&]\s*
            (?:y\s*=\s*([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+)))
        |
            (?:y\s*=\s*([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+)))\s*[,;&]\s*
            (?:x\s*=\s*([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+)))
        |
            (?:x\s*=\s*([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+)))\s*(?:and|,|;)\s*
            (?:y\s*=\s*([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+)))
        |
            (?:y\s*=\s*([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+)))\s*(?:and|,|;)\s*
            (?:x\s*=\s*([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+)))
        )
        |
        # Format: (x, y) or (x , y)
        \(\s*([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+))\s*,\s*
          ([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+))\s*\)
    )$
    """,
    re.ASCII | re.IGNORECASE | re.VERBOSE,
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


def parse_system(text: str) -> tuple[Fraction, Fraction]:
    """Read a system answer like "x = 3, y = 2" or "(3, 2)", returning (x, y)."""
    cleaned = "".join(text.split()).replace("\u2212", "-")
    match = _SYSTEM.fullmatch(cleaned)
    if not match:
        raise ValueError("Type an answer like x = 3, y = 2 or (3, 2).")
    
    # Groups 1-2: x=..., y=... with comma/semicolon
    # Groups 3-4: y=..., x=... with comma/semicolon
    # Groups 5-6: x=..., y=... with "and"
    # Groups 7-8: y=..., x=... with "and"
    # Groups 9-10: (x, y) format
    if match.group(1) is not None:
        x_str, y_str = match.group(1), match.group(2)
    elif match.group(3) is not None:
        y_str, x_str = match.group(3), match.group(4)
    elif match.group(5) is not None:
        x_str, y_str = match.group(5), match.group(6)
    elif match.group(7) is not None:
        y_str, x_str = match.group(7), match.group(8)
    else:
        x_str, y_str = match.group(9), match.group(10)
    
    return Fraction(x_str), Fraction(y_str)


class Practice:
    """One problem, and how much of its solution has been shown."""

    def __init__(self, problem: Equation | Inequality | System) -> None:
        self.problem = problem
        if isinstance(problem, Inequality):
            self._steps = solve_inequality(problem)
        elif isinstance(problem, System):
            self._steps = solve_system(problem)
        else:
            self._steps = solve(problem)
        self._shown = 0

    @property
    def solution_shown(self) -> bool:
        return self._shown > len(self._steps)

    def is_correct(self, text: str) -> bool:
        if isinstance(self.problem, Inequality):
            sign, number = parse_inequality(text)
            expected = self._steps[-1].result
            return sign == expected.sign and number == expected.d
        elif isinstance(self.problem, System):
            x, y = parse_system(text)
            expected = self._steps[-1].result
            expected_x = expected.first.c
            expected_y = expected.second.c
            return x == expected_x and y == expected_y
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
