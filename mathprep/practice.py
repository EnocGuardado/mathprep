"""Check answers and reveal help one step at a time."""

import re
from fractions import Fraction

from .linear import Equation, solve
from .inequalities import Inequality, solve as solve_inequality
from .systems import System, solve as solve_system
from .quadratics import Quadratic, solve as solve_quadratic

# A number: optional sign, then either a fraction with non-zero denominator,
# a decimal, or an integer.  Used by all parsers.
_NUMBER = r"[+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+)"

_ANSWER = re.compile(r"(?:x\s*=\s*)?(" + _NUMBER + ")", re.ASCII | re.IGNORECASE)

# Outer (?: ... ) wraps both alternatives; groups are:
# 1: sign (x > n), 2: number (x > n), 3: number (n < x), 4: sign (n < x)
_INEQUALITY = re.compile(
    r"(?:x\s*([<>]=?|[≤≥])\s*(" + _NUMBER + r")|"
    r"(" + _NUMBER + r")\s*([<>]=?|[≤≥])\s*x)",
    re.ASCII | re.IGNORECASE,
)

# Match x and y values in any order, with various separators
# Supports: "x = 3, y = 2", "y = 2, x = 3", "x=3 and y=2", "(3, 2)", etc.
_SYSTEM = re.compile(
    r"""
    ^(?:
        # Format: x=..., y=... or y=..., x=... with various separators
        (?:
            x\s*=\s*(?P<x1>{num})\s*[,;&]\s*
            y\s*=\s*(?P<y1>{num})
        |
            y\s*=\s*(?P<y2>{num})\s*[,;&]\s*
            x\s*=\s*(?P<x2>{num})
        |
            x\s*=\s*(?P<x3>{num})\s*(?:and|,|;)\s*
            y\s*=\s*(?P<y3>{num})
        |
            y\s*=\s*(?P<y4>{num})\s*(?:and|,|;)\s*
            x\s*=\s*(?P<x4>{num})
        )
        |
        # Format: (x, y) or (x , y)
        \(\s*(?P<x5>{num})\s*,\s*(?P<y5>{num})\s*\)
    )$
    """.format(num=_NUMBER),
    re.ASCII | re.IGNORECASE | re.VERBOSE,
)

# Quadratic: two solutions in any order, e.g. "x = -3 or x = -2", "-3, -2", "-3 and -2"
_QUADRATIC = re.compile(
    r"""
    ^(?:
        # Format: x = ..., x = ... or x = ..., x = ...
        (?:
            x\s*=\s*(?P<x1>{num})\s*(?:or|,|;|and)\s*
            x\s*=\s*(?P<x2>{num})
        )
        |
        # Format: just two numbers separated by comma, semicolon, "and", or "or"
        (?P<n1>{num})\s*(?:,|;|and|or)\s*(?P<n2>{num})
    )$
    """.format(num=_NUMBER),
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
    
    # Use named groups - exactly one of x1..x5 and y1..y5 will be non-None
    for i in range(1, 6):
        x_str = match.group(f"x{i}")
        if x_str is not None:
            y_str = match.group(f"y{i}")
            return Fraction(x_str), Fraction(y_str)
    
    raise ValueError("Type an answer like x = 3, y = 2 or (3, 2).")


def parse_quadratic(text: str) -> tuple[Fraction, Fraction]:
    """Read a quadratic answer like "x = -3 or x = -2", "-3, -2" or "-3 and -2",
    returning a tuple of the two solutions in sorted order."""
    cleaned = "".join(text.split()).replace("\u2212", "-")
    match = _QUADRATIC.fullmatch(cleaned)
    if not match:
        raise ValueError("Type two solutions, such as x = -3 or x = -2, -3, -2, or -3 and -2.")
    
    if match.group("x1") is not None:
        # Format: x = ..., x = ...
        n1 = Fraction(match.group("x1"))
        n2 = Fraction(match.group("x2"))
    else:
        # Format: just two numbers
        n1 = Fraction(match.group("n1"))
        n2 = Fraction(match.group("n2"))
    
    # Return sorted
    return (n1, n2) if n1 <= n2 else (n2, n1)


class Practice:
    """One problem, and how much of its solution has been shown."""

    def __init__(self, problem: Equation | Inequality | System | Quadratic) -> None:
        self.problem = problem
        if isinstance(problem, Inequality):
            self._steps = solve_inequality(problem)
        elif isinstance(problem, System):
            self._steps = solve_system(problem)
        elif isinstance(problem, Quadratic):
            self._steps = solve_quadratic(problem)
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
        elif isinstance(self.problem, Quadratic):
            try:
                n1, n2 = parse_quadratic(text)
            except ValueError:
                # Check if they gave a single valid number
                try:
                    parse_answer(text)
                    # Valid number format but only one solution - wrong answer
                    return False
                except ValueError:
                    # Not a valid number either - unreadable input
                    raise
            expected = self._steps[-1].result
            # expected.result is a string like "x = -3 or x = -2"
            # We need to parse the roots from the quadratic
            roots = self.problem.roots()
            return n1 == roots[0] and n2 == roots[1]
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