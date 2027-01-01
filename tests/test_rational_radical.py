"""Tests for the rational_radical module."""

import random
import unittest

from mathprep.rational_radical import LEVELS, Radical, RadicalBothSides, Rational, new_problem, solve
from mathprep.quadratics import Quadratic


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

    def test_b_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            Rational(12, 0, 3)

    def test_c_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            Rational(12, 2, 0)


class SolveRationalTest(unittest.TestCase):
    def test_example_1(self):
        rat = Rational(12, -1, 3)
        steps = solve(rat)

        expected = [
            ("Multiply both sides by x - 1.", "12 = 3(x - 1)"),
            ("Divide both sides by 3.", "4 = x - 1"),
            ("Add 1 to both sides.", "x = 5"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])

    def test_example_2(self):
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


class RadicalStrTest(unittest.TestCase):
    def test_str_representation(self):
        # Example 1: sqrt(2x + 3) = 5
        rad1 = Radical(2, 3, 5)
        self.assertEqual("sqrt(2x + 3) = 5", str(rad1))

        # Example 2: sqrt(-3x - 2) = 4
        rad2 = Radical(-3, -2, 4)
        self.assertEqual("sqrt(-3x - 2) = 4", str(rad2))

    def test_a_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            Radical(0, 3, 5)

    def test_b_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            Radical(2, 0, 5)

    def test_c_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            Radical(2, 3, -5)


class SolveRadicalTest(unittest.TestCase):
    def test_example_1(self):
        rad = Radical(2, 3, 5)
        steps = solve(rad)

        expected = [
            ("Square both sides.", "2x + 3 = 25"),
            ("Subtract 3 from both sides.", "2x = 22"),
            ("Divide both sides by 2.", "x = 11"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])

    def test_example_2(self):
        rad = Radical(-3, -2, 4)
        steps = solve(rad)

        expected = [
            ("Square both sides.", "-3x - 2 = 16"),
            ("Add 2 to both sides.", "-3x = 18"),
            ("Divide both sides by -3.", "x = -6"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])

    def test_answer_method(self):
        # Example 1: x = 11
        rad1 = Radical(2, 3, 5)
        self.assertEqual(11, rad1.answer())

        # Example 2: x = -6
        rad2 = Radical(-3, -2, 4)
        self.assertEqual(-6, rad2.answer())


class NewProblemLevel2Test(unittest.TestCase):
    def test_level_2_constraints_and_answer(self):
        rng = random.Random(42)
        for _ in range(200):
            rad = new_problem(2, rng)

            # Verify answer is a whole number from -10 to 10
            ans = rad.answer()
            self.assertGreaterEqual(ans, -10)
            self.assertLessEqual(ans, 10)

            # Verify a is from -5 to 5 and not 0, 1, -1
            self.assertGreaterEqual(rad.a, -5)
            self.assertLessEqual(rad.a, 5)
            self.assertNotEqual(rad.a, 0, "a should not be zero")
            self.assertNotEqual(abs(rad.a), 1, "a should not be 1 or -1")

            # Verify b is from -20 to 20 and not 0
            self.assertGreaterEqual(rad.b, -20)
            self.assertLessEqual(rad.b, 20)
            self.assertNotEqual(rad.b, 0, "b should not be zero")

            # Verify c is from 1 to 9
            self.assertGreaterEqual(rad.c, 1)
            self.assertLessEqual(rad.c, 9)

            # Verify the equation holds: sqrt(a*x + b) = c
            # i.e., a*x + b = c^2
            self.assertEqual(rad.a * ans + rad.b, rad.c * rad.c)

            # Verify the steps produce the correct answer
            steps = solve(rad)
            self.assertEqual(str(ans), steps[-1].result.split("=")[1].strip())


class RadicalBothSidesTest(unittest.TestCase):
    def test_example_1_question_and_steps(self):
        # Example 1: sqrt(x + 7) = x + 1
        prob = RadicalBothSides(7, 1)
        self.assertEqual("sqrt(x + 7) = x + 1", str(prob))

        steps = solve(prob)
        expected = [
            ("Square both sides.", "x + 7 = x^2 + 2x + 1"),
            ("Move everything to one side.", "x^2 + x - 6 = 0"),
            ("Factor the quadratic.", "(x + 3)(x - 2) = 0"),
            ("Set each factor equal to zero.", "x + 3 = 0 or x - 2 = 0"),
            ("Solve for x.", "x = -3 or x = 2"),
            ("Check x = -3 in the original equation.", "sqrt(4) = 2, but -3 + 1 = -2, so x = -3 is not a solution"),
            ("Check x = 2 in the original equation.", "sqrt(9) = 3 and 2 + 1 = 3, so x = 2"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])

        # Check answer is the true solution
        self.assertEqual(2, prob.answer())

    def test_example_2_question_and_steps(self):
        # Example 2: sqrt(x + 10) = x - 2
        prob = RadicalBothSides(10, -2)
        self.assertEqual("sqrt(x + 10) = x - 2", str(prob))

        steps = solve(prob)
        expected = [
            ("Square both sides.", "x + 10 = x^2 - 4x + 4"),
            ("Move everything to one side.", "x^2 - 5x - 6 = 0"),
            ("Factor the quadratic.", "(x + 1)(x - 6) = 0"),
            ("Set each factor equal to zero.", "x + 1 = 0 or x - 6 = 0"),
            ("Solve for x.", "x = -1 or x = 6"),
            ("Check x = -1 in the original equation.", "sqrt(9) = 3, but -1 - 2 = -3, so x = -1 is not a solution"),
            ("Check x = 6 in the original equation.", "sqrt(16) = 4 and 6 - 2 = 4, so x = 6"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])

        # Check answer is the true solution
        self.assertEqual(6, prob.answer())

    def test_b_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            RadicalBothSides(0, 1)

    def test_d_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            RadicalBothSides(7, 0)

    def test_both_true_raises_value_error(self):
        # (1, 1) has two true solutions
        with self.assertRaises(ValueError):
            RadicalBothSides(1, 1)

    def test_no_whole_number_solutions_raises_value_error(self):
        # (2, 1) has no whole-number solutions
        with self.assertRaises(ValueError):
            RadicalBothSides(2, 1)

    def test_no_solutions_raises_value_error(self):
        # (-5, 1) has no solutions (discriminant negative)
        with self.assertRaises(ValueError):
            RadicalBothSides(-5, 1)

    def test_false_solution_checked_first(self):
        # The false solution should always be checked first
        prob1 = RadicalBothSides(7, 1)
        steps1 = solve(prob1)
        # x = -3 (false) checked before x = 2 (true)
        check_steps = [s for s in steps1 if s.instruction.startswith("Check x = ")]
        # Parse "Check x = -3 in the original equation."
        false_sol1 = int(check_steps[0].instruction.split("x = ")[1].split(" ")[0])
        true_sol1 = int(check_steps[1].instruction.split("x = ")[1].split(" ")[0])
        self.assertEqual(-3, false_sol1)
        self.assertEqual(2, true_sol1)

        prob2 = RadicalBothSides(10, -2)
        steps2 = solve(prob2)
        check_steps2 = [s for s in steps2 if s.instruction.startswith("Check x = ")]
        false_sol2 = int(check_steps2[0].instruction.split("x = ")[1].split(" ")[0])
        true_sol2 = int(check_steps2[1].instruction.split("x = ")[1].split(" ")[0])
        self.assertEqual(-1, false_sol2)
        self.assertEqual(6, true_sol2)


class NewProblemLevel3Test(unittest.TestCase):
    def test_level_3_constraints_and_answer(self):
        rng = random.Random(42)
        for _ in range(200):
            prob = new_problem(3, rng)

            # Verify d is from -5 to 5 and not 0
            self.assertGreaterEqual(prob.d, -5)
            self.assertLessEqual(prob.d, 5)
            self.assertNotEqual(prob.d, 0, "d should not be zero")

            # Verify b is not 0
            self.assertNotEqual(prob.b, 0, "b should not be zero")

            # Verify the value of x + d at the answer is from 2 to 6
            ans = prob.answer()
            x_plus_d = ans + prob.d
            self.assertGreaterEqual(x_plus_d, 2)
            self.assertLessEqual(x_plus_d, 6)

            # Verify the equation holds: sqrt(x + b) = x + d
            # i.e., x + b = (x + d)^2 at the answer
            self.assertEqual(ans + prob.b, (ans + prob.d) ** 2)

            # Verify the true solution fits the original equation
            self.assertEqual((ans + prob.b) ** 0.5, ans + prob.d)

            # Verify the other solution of the quadratic does not fit
            steps = solve(prob)
            # Find the false solution from the check steps
            check_steps = [s for s in steps if s.instruction.startswith("Check x = ")]
            false_sol = int(check_steps[0].instruction.split("x = ")[1].split(" ")[0])
            # The false solution should make the equation false
            self.assertNotEqual((false_sol + prob.b) ** 0.5, false_sol + prob.d)

            # Verify the steps produce the correct answer (last step is check of true solution)
            # Format: "sqrt(...) = ... and ... = ..., so x = ans"
            last_step = steps[-1].result
            self.assertTrue(last_step.endswith(f"so x = {ans}"), f"Last step doesn't end with 'so x = {ans}': {last_step}")


class UnknownLevelTest(unittest.TestCase):
    def test_unknown_level_raises_value_error(self):
        rng = random.Random(42)
        with self.assertRaises(ValueError):
            new_problem(0, rng)

        with self.assertRaises(ValueError):
            new_problem(99, rng)


class LEVELSTest(unittest.TestCase):
    def test_levels_has_level_1_and_2(self):
        self.assertEqual(
            {1: "x in the denominator", 2: "x under a square root", 3: "x on both sides of a square root"},
            LEVELS
        )


if __name__ == "__main__":
    unittest.main()
