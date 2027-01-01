"""Tests for the rational_radical module."""

import random
import unittest

from mathprep.rational_radical import LEVELS, Rational, new_problem, solve


class RationalStrTest(unittest.TestCase):
    def test_str_representation(self):
        # Example 1: 12/(x - 1) = 3
        rat1 = Rational(12, -1, 3)
        self.assertEqual("12/(x - 1) = 3", str(rat1))

        # Example 2: 12/(x + 2) = -4
        rat2 = Rational(12, 2, -4)
        self.assertEqual("12/(x + 2) = -4", str(rat2))

        # Additional cases
        rat3 = Rational(10, 5, 2)
        self.assertEqual("10/(x + 5) = 2", str(rat3))

        rat4 = Rational(-6, -3, 2)
        self.assertEqual("-6/(x - 3) = 2", str(rat4))


class SolveRationalTest(unittest.TestCase):
    def test_example_1(self):
        # Example 1: Rational(12, -1, 3)
        # Question: 12/(x - 1) = 3
        # Steps:
        # - Multiply both sides by x - 1. -> 12 = 3(x - 1)
        # - Divide both sides by 3. -> 4 = x - 1
        # - Add 1 to both sides. -> x = 5
        rat = Rational(12, -1, 3)
        steps = solve(rat)

        expected = [
            ("Multiply both sides by x - 1.", "12 = 3(x - 1)"),
            ("Divide both sides by 3.", "4 = x - 1"),
            ("Add 1 to both sides.", "x = 5"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])

    def test_example_2(self):
        # Example 2: Rational(12, 2, -4)
        # Question: 12/(x + 2) = -4
        # Steps:
        # - Multiply both sides by x + 2. -> 12 = -4(x + 2)
        # - Divide both sides by -4. -> -3 = x + 2
        # - Subtract 2 from both sides. -> x = -5
        rat = Rational(12, 2, -4)
        steps = solve(rat)

        expected = [
            ("Multiply both sides by x + 2.", "12 = -4(x + 2)"),
            ("Divide both sides by -4.", "-3 = x + 2"),
            ("Subtract 2 from both sides.", "x = -5"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])

    def test_answer_method(self):
        # Example 1: x = 5
        rat1 = Rational(12, -1, 3)
        self.assertEqual(5, rat1.answer())

        # Example 2: x = -5
        rat2 = Rational(12, 2, -4)
        self.assertEqual(-5, rat2.answer())

        # Additional: Rational(10, 5, 2) -> x = 10/2 - 5 = 5 - 5 = 0
        rat3 = Rational(10, 5, 2)
        self.assertEqual(0, rat3.answer())

        # Rational(-6, -3, 2) -> x = -6/2 - (-3) = -3 + 3 = 0
        rat4 = Rational(-6, -3, 2)
        self.assertEqual(0, rat4.answer())


class NewProblemLevel1Test(unittest.TestCase):
    def test_level_1_constraints_and_answer(self):
        rng = random.Random(42)
        for _ in range(200):
            rat = new_problem(1, rng)

            # Verify answer is a whole number from -10 to 10
            ans = rat.answer()
            self.assertGreaterEqual(ans, -10)
            self.assertLessEqual(ans, 10)

            # Verify b is from -10 to 10 and not 0
            self.assertGreaterEqual(rat.b, -10)
            self.assertLessEqual(rat.b, 10)
            self.assertNotEqual(rat.b, 0, "b should not be zero")

            # Verify c is from -5 to 5 and not 0, 1, -1
            self.assertGreaterEqual(rat.c, -5)
            self.assertLessEqual(rat.c, 5)
            self.assertNotEqual(rat.c, 0, "c should not be zero")
            self.assertNotEqual(abs(rat.c), 1, "c should not be 1 or -1")

            # Verify denominator is never 0 at the answer
            self.assertNotEqual(ans + rat.b, 0, "Denominator would be zero at the answer")

            # Verify the equation holds: a/(x + b) = c
            # i.e., a = c * (x + b)
            self.assertEqual(rat.a, rat.c * (ans + rat.b))

            # Verify the steps produce the correct answer
            steps = solve(rat)
            self.assertEqual(str(ans), steps[-1].result.split("=")[1].strip())


class UnknownLevelTest(unittest.TestCase):
    def test_unknown_level_raises_value_error(self):
        rng = random.Random(42)
        with self.assertRaises(ValueError):
            new_problem(2, rng)

        with self.assertRaises(ValueError):
            new_problem(0, rng)

        with self.assertRaises(ValueError):
            new_problem(99, rng)


class LEVELSTest(unittest.TestCase):
    def test_levels_has_only_level_1(self):
        from mathprep.rational_radical import LEVELS

        self.assertEqual({1: "x in the denominator"}, LEVELS)


if __name__ == "__main__":
    unittest.main()
