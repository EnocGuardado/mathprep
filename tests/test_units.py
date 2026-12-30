"""Tests for the units module."""

import unittest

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
        self.assertIn(1, unit.levh)
        self.assertIn(2, unit.levh)
        self.assertIn(3, unit.levh)

    def test_unit_is_frozen(self) -> None:
        unit = UNITS[0]
        with self.assertRaises(AttributeError):
            unit.slug = "other"


if __name__ == "__main__":
    unittest.main()