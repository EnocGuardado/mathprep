"""Tests for the units module."""

import random
import unittest

from mathprep.linear import solve
from mathprep.units import UNITS, Unit


class UnitsTest(unittest.TestCase):
    def test_units_is_not_empty(self) -> None:
        self.assertGreater(len(UNITS), 0)

    def test_units_contains_only_unit_objects(self) -> None:
        for unit in UNITS:
            self.assertIsInstance(unit, Unit)

    def test_first_unit_is_linear_equations(self) -> None:
        unit = UNITS[0]
        self.assertEqual(unit.slug, "linear-equations")
        self.assertEqual(unit.name, "Solving linear equations")

    def test_unit_has_levels(self) -> None:
        unit = UNITS[0]
        self.assertIn(1, unit.levels)
        self.assertIn(2, unit.levels)
        self.assertIn(3, unit.levels)

    def test_unit_is_frozen(self) -> None:
        unit = UNITS[0]
        with self.assertRaises(AttributeError):
            unit.slug = "other"

    def test_new_problem_creates_problems_for_each_level(self) -> None:
        unit = UNITS[0]
        rng = random.Random(42)
        for level in unit.levels:
            for _ in range(10):
                problem = unit.new_problem(level, rng)
                steps = solve(problem)
                self.assertEqual(level, len(steps), f"Level {level} problem: {problem}")


if __name__ == "__main__":
    unittest.main()
