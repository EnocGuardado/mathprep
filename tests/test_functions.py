"""Tests for the functions module."""

import random
import unittest

from mathprep.functions import Evaluation, Polynomial, new_problem, solve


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

        self.assertEqual(3, len(steps))
        self.assertEqual("Substitute x.", steps[0].instruction)
        self.assertEqual("2(2)^2 + 3(2) + 1", steps[0].result)
        self.assertEqual("Evaluate powers.", steps[1].instruction)
        self.assertEqual("8 + 6 + 1", steps[1].result)
        self.assertEqual("Add.", steps[2].instruction)
        self.assertEqual("15", steps[2].result)

    def test_quadratic_negative_x(self):
        # f(x) = 2x^2 - x + 1. Find f(-2).
        eval2 = Evaluation(Polynomial(2, -1, 1), -2)
        steps = solve(eval2)

        self.assertEqual(3, len(steps))
        self.assertEqual("2(-2)^2 - (-2) + 1", steps[0].result)
        self.assertEqual("8 + 2 + 1", steps[1].result)
        self.assertEqual("11", steps[2].result)

    def test_negative_leading_coefficient(self):
        # f(x) = -x^2 + 4x. Find f(3).
        eval3 = Evaluation(Polynomial(-1, 4, 0), 3)
        steps = solve(eval3)

        self.assertEqual(3, len(steps))
        self.assertEqual("-(3)^2 + 4(3)", steps[0].result)
        self.assertEqual("-9 + 12", steps[1].result)
        self.assertEqual("3", steps[2].result)

    def test_linear(self):
        # f(x) = 3x - 5. Find f(1).
        eval4 = Evaluation(Polynomial(0, 3, -5), 1)
        steps = solve(eval4)

        self.assertEqual(3, len(steps))
        self.assertEqual("3(1) - 5", steps[0].result)
        self.assertEqual("3 - 5", steps[1].result)
        self.assertEqual("-2", steps[2].result)


class NewProblemTest(unittest.TestCase):
    def test_level_1_has_x2_term(self):
        rng = random.Random(42)
        for _ in range(200):
            eval_problem = new_problem(1, rng)
            # Must have x^2 term
            self.assertNotEqual(eval_problem.f.a, 0, "a should not be zero (must have x^2 term)")

    def test_level_1_answer_in_range(self):
        rng = random.Random(42)
        for _ in range(200):
            eval_problem = new_problem(1, rng)
            ans = eval_problem.answer()
            self.assertGreaterEqual(ans, -100)
            self.assertLessEqual(ans, 100)

    def test_level_1_answer_correct(self):
        rng = random.Random(42)
        for _ in range(200):
            eval_problem = new_problem(1, rng)
            # Verify answer is correct
            expected = eval_problem.f.evaluate(eval_problem.x)
            self.assertEqual(eval_problem.answer(), expected)

    def test_level_1_solve_steps_correct(self):
        rng = random.Random(42)
        for _ in range(50):
            eval_problem = new_problem(1, rng)
            steps = solve(eval_problem)

            # Check the final answer matches
            self.assertEqual(str(eval_problem.answer()), steps[2].result)

            # Check the substituted expression evaluates to the answer.
            # We can't easily parse the substituted expression, but we can verify
            # the answer is consistent.
            expected = (
                eval_problem.f.a * eval_problem.x * eval_problem.x
                + eval_problem.f.b * eval_problem.x
                + eval_problem.f.c
            )
            self.assertEqual(expected, eval_problem.answer())


if __name__ == "__main__":
    unittest.main()
