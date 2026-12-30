"""Units: collections of lessons and practice problems."""

from dataclasses import dataclass
from pathlib import Path

from . import practice
from .linear import LEVELS, new_problem


@dataclass(frozen=True)
class Unit:
    """A topic with lessons, practice and progress tracking."""

    slug: str
    name: str
    levh: dict[int, str]


UNITS = [
    Unit(
        slug="linear-equations",
        name="Solving linear equations",
        levh=LEVELS,
    ),
]