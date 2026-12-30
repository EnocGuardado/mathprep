"""Units: collections of lessons and practice problems."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from .linear import LEVELS

if TYPE_CHECKING:
    from .linear import Equation
    import random


def new_problem(level: int, rng: "random.Random") -> "Equation":
    """Placeholder - actual implementation is in linear.py."""
    from .linear import new_problem as np
    return np(level, rng)


@dataclass(frozen=True)
class Unit:
    """A topic with lessons, practice and progress tracking."""

    slug: str
    name: str
    levels: dict[int, str]
    new_problem: Callable[[int, "random.Random"], "Equation"]


UNITS = [
    Unit(
        slug="linear-equations",
        name="Solving linear equations",
        levels=LEVELS,
        new_problem=new_problem,
    ),
]