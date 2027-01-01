"""Units: collections of lessons and practice problems."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from mathprep.functions import LEVELS as FUNC_LEVELS
from mathprep.functions import new_problem as new_function_problem
from mathprep.inequalities import LEVELS as INEQ_LEVELS
from mathprep.inequalities import new_problem as new_inequality_problem
from mathprep.linear import LEVELS as EQ_LEVELS
from mathprep.linear import new_problem as new_equation_problem
from mathprep.quadratics import LEVELS as QUAD_LEVELS
from mathprep.quadratics import new_problem as new_quadratic_problem
from mathprep.systems import LEVELS as SYS_LEVELS
from mathprep.systems import new_problem as new_system_problem

if TYPE_CHECKING:
    import random

    from .functions import Evaluation
    from .linear import Equation
    from .quadratics import Quadratic
    from .systems import System

Problem = Equation | Evaluation | Quadratic | System


@dataclass(frozen=True)
class Unit:
    """A topic with lessons, practice and progress tracking."""

    slug: str
    name: str
    levels: dict[int, str]
    new_problem: Callable[[int, "random.Random"], Problem]
    answer_label: str = "x ="


UNITS = [
    Unit(
        slug="linear-equations",
        name="Solving linear equations",
        levels=EQ_LEVELS,
        new_problem=new_equation_problem,
    ),
    Unit(
        slug="linear-inequalities",
        name="Solving linear inequalities",
        levels=INEQ_LEVELS,
        new_problem=new_inequality_problem,
        answer_label="Answer (such as x > 4):",
    ),
    Unit(
        slug="systems-of-equations",
        name="Solving systems of equations",
        levels=SYS_LEVELS,
        new_problem=new_system_problem,
        answer_label="Answer (such as x = 3, y = 2):",
    ),
    Unit(
        slug="quadratics-by-factoring",
        name="Solving quadratics by factoring",
        levels=QUAD_LEVELS,
        new_problem=new_quadratic_problem,
        answer_label="Answer (such as x = -3 or x = -2):",
    ),
    Unit(
        slug="functions",
        name="Functions",
        levels=FUNC_LEVELS,
        new_problem=new_function_problem,
        answer_label="Answer (such as 15):",
    ),
]
