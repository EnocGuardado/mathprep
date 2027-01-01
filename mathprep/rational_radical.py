"""Rational and radical equations: problems, exact answers and solution steps."""

import random
from dataclasses import dataclass

from mathprep.functions import Polynomial, Step
from mathprep.quadratics import Quadratic
from mathprep.quadratics import solve as solve_quadratic


@dataclass(frozen=True)
class Rational:
    """Represent a rational equation a/(x + b) = c."""

    a: int
    b: int
    c: int

    def __post_init__(self):
        if self.b == 0:
            raise ValueError("b cannot be zero")
        if self.c == 0:
            raise ValueError("c cannot be zero")

    def __str__(self) -> str:
        denom = str(Polynomial(0, 1, self.b))
        return f"{self.a}/({denom}) = {self.c}"

    def answer(self) -> int:
        """Return the solution x = a/c - b."""
        return self.a // self.c - self.b


@dataclass(frozen=True)
class Radical:
    """Represent a radical equation sqrt(a*x + b) = c."""

    a: int
    b: int
    c: int

    def __post_init__(self):
        if self.a == 0:
            raise ValueError("a cannot be zero")
        if self.b == 0:
            raise ValueError("b cannot be zero")
        if self.c < 0:
            raise ValueError("c cannot be negative")

    def __str__(self) -> str:
        poly = Polynomial(0, self.a, self.b)
        return f"sqrt({poly}) = {self.c}"

    def answer(self) -> int:
        """Return the solution x = (c^2 - b) / a."""
        return (self.c * self.c - self.b) // self.a


@dataclass(frozen=True)
class RadicalBothSides:
    """Represent a radical equation sqrt(x + b) = x + d."""

    b: int
    d: int

    def __post_init__(self):
        if self.b == 0:
            raise ValueError("b cannot be zero")
        if self.d == 0:
            raise ValueError("d cannot be zero")

        # Solve the quadratic x + b = (x + d)^2 = x^2 + 2dx + d^2
        # x^2 + (2d - 1)x + (d^2 - b) = 0
        quad = Quadratic(1, 2 * self.d - 1, self.d * self.d - self.b)

        # Get the two roots
        try:
            roots = quad.roots()
        except ValueError as err:
            raise ValueError("quadratic has no real roots") from err

        if len(roots) != 2 or roots[0] == roots[1]:
            raise ValueError("quadratic does not have two distinct roots")

        # Check which roots are whole numbers
        whole_roots = [r for r in roots if r.denominator == 1]
        if len(whole_roots) != 2:
            raise ValueError("not both solutions are whole numbers")

        # Check each in the original equation: sqrt(x + b) = x + d
        # Valid if x + d >= 0 and x + b = (x + d)^2
        true_solutions = []
        false_solutions = []
        for r in whole_roots:
            x = r.numerator
            lhs = x + self.b
            rhs = x + self.d
            if rhs >= 0 and lhs == rhs * rhs:
                true_solutions.append(x)
            else:
                false_solutions.append(x)

        if len(true_solutions) != 1 or len(false_solutions) != 1:
            raise ValueError("must have exactly one true and one false whole-number solution")

        # Store for later use
        object.__setattr__(self, '_true_solution', true_solutions[0])
        object.__setattr__(self, '_false_solution', false_solutions[0])
        object.__setattr__(self, '_quadratic', quad)

    def __str__(self) -> str:
        left = f"sqrt(x + {self.b})" if self.b > 0 else f"sqrt(x - {abs(self.b)})"
        right = f"x + {self.d}" if self.d > 0 else f"x - {abs(self.d)}"
        return f"{left} = {right}"

    def answer(self) -> int:
        """Return the one true solution."""
        return self._true_solution


def _format_add_subtract(b: int) -> str:
    """Return the instruction for adding or subtracting b from both sides."""
    if b > 0:
        return f"Subtract {b} from both sides."
    else:
        return f"Add {abs(b)} to both sides."


def solve(problem: Rational | Radical | RadicalBothSides) -> list[Step]:
    """Solve a rational or radical equation, returning the ordered steps."""
    if isinstance(problem, Rational):
        denom_str = str(Polynomial(0, 1, problem.b))

        # Step 1: Multiply both sides by (x + b)
        step1_instr = f"Multiply both sides by {denom_str}."
        step1_result = f"{problem.a} = {problem.c}({denom_str})"

        # Step 2: Divide both sides by c
        step2_instr = f"Divide both sides by {problem.c}."
        div_result = problem.a // problem.c
        step2_result = f"{div_result} = {denom_str}"

        # Step 3: Add/subtract b to isolate x
        step3_instr = _format_add_subtract(problem.b)
        step3_result = f"x = {problem.answer()}"

        return [
            Step(step1_instr, step1_result),
            Step(step2_instr, step2_result),
            Step(step3_instr, step3_result),
        ]

    if isinstance(problem, Radical):
        poly = Polynomial(0, problem.a, problem.b)
        c_squared = problem.c * problem.c

        # Step 1: Square both sides
        step1_instr = "Square both sides."
        step1_result = f"{poly} = {c_squared}"

        # Step 2: Add/subtract b
        step2_instr = _format_add_subtract(problem.b)
        step2_result = f"{problem.a}x = {c_squared - problem.b}"

        # Step 3: Divide by a
        step3_instr = f"Divide both sides by {problem.a}."
        step3_result = f"x = {problem.answer()}"

        return [
            Step(step1_instr, step1_result),
            Step(step2_instr, step2_result),
            Step(step3_instr, step3_result),
        ]

    # RadicalBothSides
    # Step 1: Square both sides
    # sqrt(x + b) = x + d  ->  x + b = (x + d)^2 = x^2 + 2dx + d^2
    left_poly = Polynomial(0, 1, problem.b)
    # Right side: (x + d)^2 = x^2 + 2dx + d^2
    right_poly = Polynomial(1, 2 * problem.d, problem.d * problem.d)
    step1_instr = "Square both sides."
    step1_result = f"{left_poly} = {right_poly}"

    # Step 2: Move everything to one side
    # x + b = x^2 + 2dx + d^2  ->  0 = x^2 + 2dx + d^2 - x - b
    # x^2 + (2d - 1)x + (d^2 - b) = 0
    quad = Quadratic(1, 2 * problem.d - 1, problem.d * problem.d - problem.b)
    step2_instr = "Move everything to one side."
    step2_result = str(quad)

    # Steps 3-5: Reuse quadratic solve for factoring and finding roots
    quad_steps = solve_quadratic(quad)
    # quad_steps has: Factor, Zero product, Solve for x
    # We need to relabel the first instruction from "Factor the quadratic." to "Factor the quadratic."
    # Actually they already match, so just use them

    def _format_x_plus_d(x: int, d: int) -> str:
        """Format x + d properly, showing as subtraction if d is negative."""
        if d > 0:
            return f"{x} + {d}"
        else:
            return f"{x} - {abs(d)}"

    # Steps 6-7: Check each solution in original equation
    # False solution first, then true solution
    false_sol = problem._false_solution
    true_sol = problem._true_solution

    # Check false solution
    false_lhs = false_sol + problem.b
    false_rhs = false_sol + problem.d
    if false_lhs >= 0:
        false_lhs_str = f"sqrt({false_lhs}) = {int(false_lhs**0.5)}"
    else:
        false_lhs_str = f"sqrt({false_lhs}) (undefined)"
    step6_instr = f"Check x = {false_sol} in the original equation."
    step6_result = (
        f"{false_lhs_str}, but {_format_x_plus_d(false_sol, problem.d)} = {false_rhs}, "
        f"so x = {false_sol} is not a solution"
    )

    # Check true solution
    true_lhs = true_sol + problem.b
    true_rhs = true_sol + problem.d
    true_lhs_str = f"sqrt({true_lhs}) = {int(true_lhs**0.5)}"
    step7_instr = f"Check x = {true_sol} in the original equation."
    step7_result = f"{true_lhs_str} and {_format_x_plus_d(true_sol, problem.d)} = {true_rhs}, so x = {true_sol}"

    return [
        Step(step1_instr, step1_result),
        Step(step2_instr, step2_result),
        *quad_steps,
        Step(step6_instr, step6_result),
        Step(step7_instr, step7_result),
    ]


def _nonzero(rng: random.Random, limit: int) -> int:
    """Return a non-zero integer between -limit and limit (inclusive)."""
    return rng.choice([-1, 1]) * rng.randint(1, limit)


def _nonzero_not_one(rng: random.Random, limit: int) -> int:
    """Return a non-zero integer between -limit and limit, excluding 1 and -1."""
    choices = [i for i in range(-limit, limit + 1) if i not in (0, 1, -1)]
    return rng.choice(choices)


LEVELS = {
    1: "x in the denominator",
    2: "x under a square root",
    3: "x on both sides of a square root",
}


def new_problem(level: int, rng: random.Random) -> Rational | Radical | RadicalBothSides:
    """Generate a random rational or radical equation problem.

    Level 1: a/(x + b) = c with one whole number as the answer.
    - Choose answer x first (whole number from -10 to 10)
    - b from -10 to 10, not 0
    - c from -5 to 5, not 0, 1, or -1
    - Compute a = c * (x + b)
    - Denominator is never 0 at the answer (x + b != 0)

    Level 2: sqrt(a*x + b) = c with one whole number as the answer.
    - Choose answer x first (whole number from -10 to 10)
    - a from -5 to 5, not 0, 1, or -1
    - c from 1 to 9
    - Compute b = c^2 - a*x
    - b must be from -20 to 20 and not 0

    Level 3: sqrt(x + b) = x + d with one whole number as the answer.
    - Choose d from -5 to 5, not 0
    - Choose true solution value (x + d) from 2 to 6
    - Then x = (x + d) - d
    - Compute b = (x + d)^2 - x
    - b must not be 0
    """
    if level == 1:
        while True:
            x = rng.randint(-10, 10)
            b = _nonzero(rng, 10)
            c = _nonzero_not_one(rng, 5)

            if x + b == 0:
                continue

            a = c * (x + b)
            return Rational(a, b, c)

    if level == 2:
        while True:
            x = rng.randint(-10, 10)
            a = _nonzero_not_one(rng, 5)
            c = rng.randint(1, 9)

            b = c * c - a * x

            if b == 0:
                continue
            if not (-20 <= b <= 20):
                continue

            return Radical(a, b, c)

    if level == 3:
        while True:
            d = _nonzero(rng, 5)
            x_plus_d = rng.randint(2, 6)
            x = x_plus_d - d
            b = x_plus_d * x_plus_d - x

            if b == 0:
                continue

            try:
                return RadicalBothSides(b, d)
            except ValueError:
                continue

    raise ValueError(f"Unknown level: {level}")
