"""Units: collections of lessons and practice problems."""

from dataclasses import dataclass
from pathlib import Path

from .linear import LEVELS, new_problem


Unit.new_problem = new_problem

@dataclass(frozen=True)
class Unit:
    """A topic with lessons, practice and progress tracking."""

    slug: str
    name: str
    levels: dict[int, str]
    new_problem: object


UNITS = [
    Unit(
        slug="linear-equations",
        name="Solving linear equations",
        levels=LEVELS,
        new_problem=Unit.new_problem,
    ),
]