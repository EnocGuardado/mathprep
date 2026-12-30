"""Units: collections of lessons and practice problems."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from .linear import LEVELS, new_problem as _new_problem_func

if TYPE_CHECKING:
    from .linear import Equation
    import random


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
        new_problem=_new_problem_func,
    ),
]