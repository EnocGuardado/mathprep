"""Tests for the functions module."""

import random
import unittest

from mathprep.functions import Composition, Evaluation, Polynomial, new_problem, solve


class PolynomialStrTest(unittest.TestCase):
    def test_str_representation(self):
        cases = {
            Polynomial(2, -3, 1): "2x^2 - 3x + 1",
            Polynomial(0, 3, -5): "3x - 5",
            Polynomial(1, 0, 0): "x^2",
            Polynomial(-1, 0, 0): "-x^2",
            Polynomial(0, 1, 0): "x",
            Polynomial(0, -1, 0): "-x",
            Polynomial(0, 0, 5): "5",
            Polynomial(0, 0, -5): "-5",
            Polynomial(2, 3, 1): "2x^2 + 3x + 1",
            Polynomial(-1, 4, 0): "-x^2 + 4x",
        }
        for poly, expected in cases.items():
            with self.subTest(poly=poly):
                self.assertEqual(expected, str(poly))


class EvaluationStrTest(unittest.TestCase):
    def test_str_representation(self):
        eval1 = Evaluation(Polynomial(2, 3, 1), 2)
        self.assertEqual("f(x) = 2x^2 + 3x + 1. Find f(2).", str(eval1))

        eval2 = Evaluation(Polynomial(2, -1, 1), -2)
        self.assertEqual("f(x) = 2x^2 - x + 1. Find f(-2).", str(eval2))

        eval3 = Evaluation(Polynomial(-1, 4, 0), 3)
        self.assertEqual("f(x) = -x^2 + 4x. Find f(3).", str(eval3))

        eval4 = Evaluation(Polynomial(0, 3, -5), 1)
        self.assertEqual("f(x) = 3x - 5. Find f(1).", str(eval4))


class SolveTest(unittest.TestCase):
    def test_quadratic_positive_x(self):
        # f(x) = 2x^2 + 3x + 1. Find f(2).
        eval1 = Evaluation(Polynomial(2, 3, 1), 2)
        steps = solve(eval1)

        expected = [
            ("Substitute 2 for x.", "2(2)^2 + 3(2) + 1"),
            ("Work out the powers and products.", "8 + 6 + 1"),
            ("Add and subtract from left to right.", "15"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])

    def test_quadratic_negative_x(self):
        # f(x) = 2x^2 - x + 1. Find f(-2).
        eval2 = Evaluation(Polynomial(2, -1, 1), -2)
        steps = solve(eval2)

        expected = [
            ("Substitute -2 for x.", "2(-2)^2 - (-2) + 1"),
            ("Work out the powers and products.", "8 + 2 + 1"),
            ("Add and subtract from left to right.", "11"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])

    def test_negative_leading_coefficient(self):
        # f(x) = -x^2 + 4x. Find f(3).
        eval3 = Evaluation(Polynomial(-1, 4, 0), 3)
        steps = solve(eval3)

        expected = [
            ("Substitute 3 for x.", "-(3)^2 + 4(3)"),
            ("Work out the powers and products.", "-9 + 12"),
            ("Add and subtract from left to right.", "3"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])

    def test_linear(self):
        # f(x) = 3x - 5. Find f(1).
        eval4 = Evaluation(Polynomial(0, 3, -5), 1)
        steps = solve(eval4)

        expected = [
            ("Substitute 1 for x.", "3(1) - 5"),
            ("Work out the powers and products.", "3 - 5"),
            ("Add and subtract from left to right.", "-2"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])


class NewProblemTest(unittest.TestCase):
    def test_level_1_has_x2_term(self):
        rng = random.Random(42)
        for _ in range(200):
            eval_problem = new_problem(1, rng)
            # Must have x^2 term
            self.assertNotEqual(eval_problem.f.a, 0, "a should not be zero (must have x^2 term)")

    def test_level_1_has_linear_term(self):
        rng = random.Random(42)
        for _ in range(200):
            eval_problem = new_problem(1, rng)
            # Must have x term (b != 0)
            self.assertNotEqual(eval_problem.f.b, 0, "b should not be zero (must have x term)")

    def test_level_1_x_not_zero(self):
        rng = random.Random(42)
        for _ in range(200):
            eval_problem = new_problem(1, rng)
            # x is never 0
            self.assertNotEqual(eval_problem.x, 0, "x should not be zero")

    def test_level_1_answer_in_range(self):
        rng = random.Random(42)
        for _ in range(200):
            eval_problem = new_problem(1, rng)
            ans = eval_problem.answer()
            self.assertGreaterEqual(ans, -100)
            self.assertLessEqual(ans, 100)

    def test_level_1_solve_and_answer_correct(self):
        rng = random.Random(42)
        for _ in range(200):
            eval_problem = new_problem(1, rng)
            steps = solve(eval_problem)

            # Compute expected answer directly in the test
            expected = (
                eval_problem.f.a * eval_problem.x * eval_problem.x
                + eval_problem.f.b * eval_problem.x
                + eval_problem.f.c
            )

            # The last step result should match the computed answer
            self.assertEqual(str(expected), steps[2].result)
            # Also verify it matches the problem's answer method
            self.assertEqual(eval_problem.answer(), expected)


if __name__ == "__main__":
    unittest.main()
