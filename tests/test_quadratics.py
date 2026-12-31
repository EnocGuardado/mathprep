"""Tests for the quadratics module."""

import random
import unittest
from fractions import Fraction

from mathprep.quadratics import LEVELS, Quadratic, Step, solve, new_problem


class QuadraticStrTest(unittest.TestCase):
    def test_str_representation(self):
        cases = {
            Quadratic(1, 5, 0): "x^2 + 5x = 0",
            Quadratic(1, -5, 6): "x^2 - 5x + 6 = 0",
            Quadratic(2, 7, 3): "2x^2 + 7x + 3 = 0",
            Quadratic(-1, 3, -2): "-x^2 + 3x - 2 = 0",
            Quadratic(1, 0, -4): "x^2 - 4 = 0",
            Quadratic(1, 5, 0): "x^2 + 5x = 0",
            Quadratic(1, -2, 0): "x^2 - 2x = 0",
        }
        for quad, expected in cases.items():
            with self.subTest(quad=quad):
                self.assertEqual(expected, str(quad))


class FactorPairsTest(unittest.TestCase):
    def test_level_1_examples(self):
        # x^2 + 5x = 0 -> x(x + 5) = 0
        quad = Quadratic(1, 5, 0)
        factors = quad.factor_pairs()
        self.assertEqual(factors, [(1, 0), (1, 5)])

        # x^2 - 3x = 0 -> x(x - 3) = 0
        quad = Quadratic(1, -3, 0)
        factors = quad.factor_pairs()
        self.assertEqual(factors, [(1, 0), (1, -3)])

    def test_level_2_examples(self):
        # x^2 + 5x + 6 = 0 -> roots -3, -2 -> (x + 3)(x + 2) = 0
        quad = Quadratic(1, 5, 6)
        factors = quad.factor_pairs()
        self.assertEqual(factors, [(1, 3), (1, 2)])

        # x^2 - 5x + 6 = 0 -> roots 2, 3 -> (x - 2)(x - 3) = 0
        quad = Quadratic(1, -5, 6)
        factors = quad.factor_pairs()
        self.assertEqual(factors, [(1, -2), (1, -3)])

        # x^2 - x - 6 = 0 -> roots -2, 3 -> (x + 2)(x - 3) = 0
        quad = Quadratic(1, -1, -6)
        factors = quad.factor_pairs()
        self.assertEqual(factors, [(1, 2), (1, -3)])

    def test_level_3_examples(self):
        # 2x^2 + 7x + 3 = 0 -> roots -3, -1/2 -> (x + 3)(2x + 1) = 0
        quad = Quadratic(2, 7, 3)
        factors = quad.factor_pairs()
        self.assertEqual(factors, [(1, 3), (2, 1)])

        # 3x^2 - 2x - 8 = 0 -> roots -4/3, 2 -> (3x + 4)(x - 2) = 0
        quad = Quadratic(3, -2, -8)
        factors = quad.factor_pairs()
        self.assertEqual(factors, [(3, 4), (1, -2)])

        # 6x^2 + 5x - 6 = 0 -> roots -3/2, 2/3 -> (2x + 3)(3x - 2) = 0
        quad = Quadratic(6, 5, -6)
        factors = quad.factor_pairs()
        self.assertEqual(factors, [(2, 3), (3, -2)])

    def test_cannot_factor_raises(self):
        # x^2 + x + 1 = 0 cannot be factored over integers
        quad = Quadratic(1, 1, 1)
        with self.assertRaises(ValueError):
            quad.factor_pairs()

        # 2x^2 + 2x + 1 = 0
        quad = Quadratic(2, 2, 1)
        with self.assertRaises(ValueError):
            quad.factor_pairs()


class RootsTest(unittest.TestCase):
    def test_integer_roots(self):
        quad = Quadratic(1, 5, 6)
        r1, r2 = quad.roots()
        self.assertEqual(r1, Fraction(-3, 1))
        self.assertEqual(r2, Fraction(-2, 1))

        quad = Quadratic(1, -5, 6)
        r1, r2 = quad.roots()
        self.assertEqual(r1, Fraction(2, 1))
        self.assertEqual(r2, Fraction(3, 1))

    def test_fraction_roots(self):
        # 2x^2 + 7x + 3 = 0 -> x = -1/2, -3
        quad = Quadratic(2, 7, 3)
        r1, r2 = quad.roots()
        self.assertEqual(r1, Fraction(-3, 1))
        self.assertEqual(r2, Fraction(-1, 2))

        # 3x^2 - 2x - 8 = 0 -> x = -4/3, 2
        quad = Quadratic(3, -2, -8)
        r1, r2 = quad.roots()
        self.assertEqual(r1, Fraction(-4, 3))
        self.assertEqual(r2, Fraction(2, 1))

    def test_distinct_roots(self):
        # Verify roots are sorted
        quad = Quadratic(1, -3, 2)
        r1, r2 = quad.roots()
        self.assertLessEqual(r1, r2)
        self.assertNotEqual(r1, r2)


class SolveTest(unittest.TestCase):
    def test_level_1_basic(self):
        # x^2 + 5x = 0 -> roots -5, 0
        quad = Quadratic(1, 5, 0)
        steps = solve(quad)

        self.assertEqual(3, len(steps))
        self.assertEqual("Factor the quadratic.", steps[0].instruction)
        self.assertEqual("x(x + 5) = 0", steps[0].result)
        self.assertEqual("Set each factor equal to zero.", steps[1].instruction)
        self.assertEqual("x = 0 or x + 5 = 0", steps[1].result)
        self.assertEqual("Solve for x.", steps[2].instruction)
        self.assertEqual("x = -5 or x = 0", steps[2].result)

    def test_level_1_negative_b(self):
        # x^2 - 3x = 0
        quad = Quadratic(1, -3, 0)
        steps = solve(quad)

        self.assertEqual("x(x - 3) = 0", steps[0].result)
        self.assertEqual("x = 0 or x - 3 = 0", steps[1].result)
        self.assertEqual("x = 0 or x = 3", steps[2].result)

    def test_level_2_basic(self):
        # x^2 + 5x + 6 = 0 -> roots -3, -2
        quad = Quadratic(1, 5, 6)
        steps = solve(quad)

        self.assertEqual(3, len(steps))
        self.assertEqual("(x + 3)(x + 2) = 0", steps[0].result)
        self.assertEqual("x + 3 = 0 or x + 2 = 0", steps[1].result)
        self.assertEqual("x = -3 or x = -2", steps[2].result)

    def test_level_2_negative_roots(self):
        # x^2 - 5x + 6 = 0 -> roots 2, 3
        quad = Quadratic(1, -5, 6)
        steps = solve(quad)

        self.assertEqual("(x - 2)(x - 3) = 0", steps[0].result)
        self.assertEqual("x - 2 = 0 or x - 3 = 0", steps[1].result)
        self.assertEqual("x = 2 or x = 3", steps[2].result)

    def test_level_2_mixed_signs(self):
        # x^2 - x - 6 = 0 -> roots -2, 3
        quad = Quadratic(1, -1, -6)
        steps = solve(quad)

        self.assertEqual("(x + 2)(x - 3) = 0", steps[0].result)
        self.assertEqual("x + 2 = 0 or x - 3 = 0", steps[1].result)
        self.assertEqual("x = -2 or x = 3", steps[2].result)

    def test_level_3_basic(self):
        # 2x^2 + 7x + 3 = 0 -> roots -3, -1/2
        quad = Quadratic(2, 7, 3)
        steps = solve(quad)

        self.assertEqual(3, len(steps))
        self.assertEqual("(x + 3)(2x + 1) = 0", steps[0].result)
        self.assertEqual("x + 3 = 0 or 2x + 1 = 0", steps[1].result)
        self.assertEqual("x = -3 or x = -1/2", steps[2].result)

    def test_level_3_fraction_roots(self):
        # 3x^2 - 2x - 8 = 0 -> roots -4/3, 2
        quad = Quadratic(3, -2, -8)
        steps = solve(quad)

        self.assertEqual("(3x + 4)(x - 2) = 0", steps[0].result)
        self.assertEqual("3x + 4 = 0 or x - 2 = 0", steps[1].result)
        self.assertEqual("x = -4/3 or x = 2", steps[2].result)

    def test_cannot_factor_raises(self):
        quad = Quadratic(1, 1, 1)
        with self.assertRaises(ValueError):
            solve(quad)

    def test_zero_leading_coefficient_raises(self):
        with self.assertRaises(ValueError):
            Quadratic(0, 1, 1)


class NewProblemTest(unittest.TestCase):
    def test_level_1_problems(self):
        rng = random.Random(42)
        for _ in range(200):
            quad = new_problem(1, rng)
            # Level 1: no constant term
            self.assertEqual(quad.c, 0)
            self.assertEqual(quad.a, 1)
            # Two distinct roots
            roots = quad.roots()
            self.assertNotEqual(roots[0], roots[1])
            # Can be factored
            factors = quad.factor_pairs()
            # Verify factorization is correct
            a, b, c = quad.a, quad.b, quad.c
            p1, q1 = factors[0]
            p2, q2 = factors[1]
            self.assertEqual(p1 * p2, a)
            self.assertEqual(p1 * q2 + q1 * p2, b)
            self.assertEqual(q1 * q2, c)

    def test_level_2_problems(self):
        rng = random.Random(42)
        for _ in range(200):
            quad = new_problem(2, rng)
            # Level 2: leading coefficient 1
            self.assertEqual(quad.a, 1)
            # Two distinct roots
            roots = quad.roots()
            self.assertNotEqual(roots[0], roots[1])
            # Can be factored
            factors = quad.factor_pairs()
            a, b, c = quad.a, quad.b, quad.c
            p1, q1 = factors[0]
            p2, q2 = factors[1]
            self.assertEqual(p1 * p2, a)
            self.assertEqual(p1 * q2 + q1 * p2, b)
            self.assertEqual(q1 * q2, c)

    def test_level_3_problems(self):
        rng = random.Random(42)
        for _ in range(200):
            quad = new_problem(3, rng)
            # Level 3: leading coefficient > 1
            self.assertGreater(quad.a, 1)
            # Two distinct roots
            roots = quad.roots()
            self.assertNotEqual(roots[0], roots[1])
            # Can be factored
            factors = quad.factor_pairs()
            a, b, c = quad.a, quad.b, quad.c
            p1, q1 = factors[0]
            p2, q2 = factors[1]
            self.assertEqual(p1 * p2, a)
            self.assertEqual(p1 * q2 + q1 * p2, b)
            self.assertEqual(q1 * q2, c)

    def test_all_levels_verify_solutions(self):
        """Verify that for all generated problems, both roots satisfy the equation."""
        rng = random.Random(123)
        for level in LEVELS:
            for _ in range(100):
                quad = new_problem(level, rng)
                roots = quad.roots()
                for root in roots:
                    # Check a*root^2 + b*root + c == 0
                    val = quad.a * root * root + quad.b * root + quad.c
                    self.assertEqual(val, 0, f"Root {root} does not satisfy {quad}")

    def test_solve_steps_verify(self):
        """Verify that solve() produces correct factored form and solutions."""
        rng = random.Random(456)
        for level in LEVELS:
            for _ in range(50):
                quad = new_problem(level, rng)
                steps = solve(quad)

                # Check factored form equals original
                # The factored form is in steps[0].result
                factored = steps[0].result
                # We can't easily parse it back, but we can check the factors multiply correctly
                factors = quad.factor_pairs()
                p1, q1 = factors[0]
                p2, q2 = factors[1]
                self.assertEqual(p1 * p2, quad.a)
                self.assertEqual(p1 * q2 + q1 * p2, quad.b)
                self.assertEqual(q1 * q2, quad.c)

                # Check solutions match roots
                roots = quad.roots()
                solutions_str = steps[2].result
                # Parse solutions like "x = -3 or x = -2" or "x = -3 or x = -1/2"
                for root in roots:
                    if root.denominator == 1:
                        expected = f"x = {root.numerator}"
                    else:
                        expected = f"x = {root.numerator}/{root.denominator}"
                    self.assertIn(expected, solutions_str)


class FormatTest(unittest.TestCase):
    def test_format_factor(self):
        from mathprep.quadratics import _format_factor
        self.assertEqual("(x + 2)", _format_factor(1, 2))
        self.assertEqual("(x - 2)", _format_factor(1, -2))
        self.assertEqual("(2x + 1)", _format_factor(2, 1))
        self.assertEqual("(2x - 1)", _format_factor(2, -1))
        self.assertEqual("(-x + 2)", _format_factor(-1, 2))
        self.assertEqual("(-x - 2)", _format_factor(-1, -2))
        self.assertEqual("x", _format_factor(1, 0))
        self.assertEqual("-x", _format_factor(-1, 0))
        self.assertEqual("2x", _format_factor(2, 0))

    def test_format_factored(self):
        from mathprep.quadratics import _format_factored
        self.assertEqual("(x + 2)(x + 3) = 0", _format_factored([(1, 2), (1, 3)]))
        self.assertEqual("x(x + 5) = 0", _format_factored([(1, 0), (1, 5)]))
        self.assertEqual("(2x + 1)(x + 3) = 0", _format_factored([(2, 1), (1, 3)]))

    def test_format_quadratic_edge_cases(self):
        self.assertEqual("x^2 - 4 = 0", str(Quadratic(1, 0, -4)))
        self.assertEqual("-x^2 + 3x - 2 = 0", str(Quadratic(-1, 3, -2)))
        self.assertEqual("2x^2 - 3 = 0", str(Quadratic(2, 0, -3)))
        self.assertEqual("x^2 + x = 0", str(Quadratic(1, 1, 0)))
        self.assertEqual("x^2 - x = 0", str(Quadratic(1, -1, 0)))


class LessonExampleTest(unittest.TestCase):
    """The worked examples in the lesson must match what the code produces."""

    def test_level_1_example(self):
        """Lesson example: x^2 + 5x = 0 -> x = -5, x = 0"""
        quad = Quadratic(1, 5, 0)
        steps = solve(quad)
        self.assertEqual("Factor the quadratic.", steps[0].instruction)
        self.assertEqual("x(x + 5) = 0", steps[0].result)
        self.assertEqual("Set each factor equal to zero.", steps[1].instruction)
        self.assertEqual("x = 0 or x + 5 = 0", steps[1].result)
        self.assertEqual("Solve for x.", steps[2].instruction)
        self.assertEqual("x = -5 or x = 0", steps[2].result)

    def test_level_2_example(self):
        """Lesson example: x^2 + 5x + 6 = 0 -> x = -3, x = -2"""
        quad = Quadratic(1, 5, 6)
        steps = solve(quad)
        self.assertEqual("Factor the quadratic.", steps[0].instruction)
        self.assertEqual("(x + 3)(x + 2) = 0", steps[0].result)
        self.assertEqual("Set each factor equal to zero.", steps[1].instruction)
        self.assertEqual("x + 3 = 0 or x + 2 = 0", steps[1].result)
        self.assertEqual("Solve for x.", steps[2].instruction)
        self.assertEqual("x = -3 or x = -2", steps[2].result)

    def test_level_3_example(self):
        """Lesson example: 2x^2 + 7x + 3 = 0 -> x = -3, x = -1/2"""
        quad = Quadratic(2, 7, 3)
        steps = solve(quad)
        self.assertEqual("Factor the quadratic.", steps[0].instruction)
        self.assertEqual("(x + 3)(2x + 1) = 0", steps[0].result)
        self.assertEqual("Set each factor equal to zero.", steps[1].instruction)
        self.assertEqual("x + 3 = 0 or 2x + 1 = 0", steps[1].result)
        self.assertEqual("Solve for x.", steps[2].instruction)
        self.assertEqual("x = -3 or x = -1/2", steps[2].result)


if __name__ == "__main__":
    unittest.main()