"""Check answers and reveal help one step at a time."""

import re
from fractions import Fraction

_ANSWER = re.compile(r"(?:x=)?([+-]?(?:\d+/0*[1-9]\d*|\d+(?:\.\d+)?|\.\d+))", re.ASCII | re.IGNORECASE)


def parse_answer(text: str) -> Fraction:
    """Read a whole number, decimal or fraction, with or without "x ="."""
    match = _ANSWER.fullmatch("".join(text.split()).replace("\u2212", "-"))
    if not match:
        raise ValueError("Type a number, such as 4, -1.5 or 3/2.")
    return Fraction(match[1])
