"""Units: collections of lessons and practice problems."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from .linear import LEVELS, new_problem

if TYPE_CHECKING:
    from .linear import Equation

new_problem_func: Callable[[int, "random.Random"], "Equation"] = new_problem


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
        new_problem=new_problem_func,
    ),
]