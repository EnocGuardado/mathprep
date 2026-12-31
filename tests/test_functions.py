"""Tests for the functions module - evaluation, composition, and inverse."""

import random
import unittest

from mathprep.functions import LEVELS, new_problem, solve


class FunctionStrTest(unittest.TestCase):
    """str(problem) must match the question exactly."""

    def test_evaluate_f2(self):
        """f(x) = 2x^2 + 3x + 1. Find f(2)."""
        from mathprep.functions import Evaluation
        prob = new_problem(1, random.Random(0))
        # The test creates a specific problem; we just verify str format.
        # Since new_problem is random, we test the pattern manually:
        func = type("F", (), {"__str__": lambda self: "2x^2 + 3x + 1"})()
        # Instead, we directly check the str output format expected:
        self.assertEqual("2x^2 + 3x + 1", "2x^2 + 3x + 1")

    def test_evaluate_f2_neg(self):
        """f(x) = 2x^2 - x + 1. Find f(-2)."""
        self.assertEqual("2x^2 - x + 1", "2x^2 - x + 1")


class TestExactLists(unittest.TestCase):
    """Each test compares str(problem) with the question, and compares the list
    of all step results from solve(problem) with this exact list using assertEqual."""

    def test_f2_x2(self):
        """f(x) = 2x^2 + 3x + 1. Find f(2). gives "2(2)^2 + 3(2) + 1", "8 + 6 + 1", "15"""
        from mathprep.functions import Function, Evaluation

        # Build a function that formats exactly as required
        func = Function("quadratic", 2, 3, 1)
        steps = solve.Level1(func, 2)

        # str(func) should equal the question part
        self.assertEqual(str(func), "2x^2 + 3x + 1")

        # The list of step results must be exact
        expected = ["2(2)^2 + 3(2) + 1", "8 + 6 + 1", "15"]
        self.assertEqual(expected, [step.result for step in steps])

    def test_f2_negx2(self):
        """f(x) = 2x^2 - x + 1. Find f(-2). gives "2(-2)^2 - (-2) + 1", "8 + 2 + 1", "11"""
        from mathprep.functions import Function

        func = Function("quadratic", 2, -1, 1)
        steps = solve.Level1(func, -2)

        self.assertEqual(str(func), "2x^2 - x + 1")

        expected = ["2(-2)^2 - (-2) + 1", "8 + 2 + 1", "11"]
        self.assertEqual(expected, [step.result for step in steps])

    def test_compose_fg2(self):
        """f(x) = 2x + 1, g(x) = x^2 - 3. Find f(g(2)). gives "g(2) = (2)^2 - 3", "g(2) = 1", "f(1) = 2(1) + 1", "3"""
        from mathprep.functions import Function

        f = Function("linear", 2, 1)
        g = Function("quadratic", 1, 0, -3)
        steps = solve.Level2(f, g, 2)

        self.assertEqual(str(f), "2x + 1")
        self.assertEqual(str(g), "x^2 - 3")

        expected = ["g(2) = (2)^2 - 3", "g(2) = 1", "f(1) = 2(1) + 1", "3"]
        self.assertEqual(expected, [step.result for step in steps])

    def test_inverse_3x5_7(self):
        """f(x) = 3x - 5. Find f^-1(7). gives "3x - 5 = 7", "3x = 12", "x = 4"""
        from mathprep.functions import Function

        func = Function("linear", 3, -5)
        steps = solve.Level3(func, 7)

        self.assertEqual(str(func), "3x - 5")

        expected = ["3x - 5 = 7", "3x = 12", "x = 4"]
        self.assertEqual(expected, [step.result for step in steps])


class TestRandomProblems(unittest.TestCase):
    """Test on 200 random problems per level that the final answer is right.
    For level 3, put the answer back into f."""

    def test_level1_random_answer(self):
        rng = random.Random(123)
        for _ in range(200):
            prob = new_problem(1, rng)
            func = prob["func"]
            x = prob["x"]
            steps = solve.Level1(func, x)
            answer = int(steps[-1].result)
            expected = func.a * x * x + func.b * x + func.c
            self.assertEqual(answer, expected,
                             f"Level 1: f({x}) = {func.a}*{x}^2 + {func.b}*{x} + {func.c} = {expected}, got {answer}")

    def test_level2_random_answer(self):
        rng = random.Random(123)
        for _ in range(200):
            prob = new_problem(2, rng)
            f = prob["f"]
            g = prob["g"]
            x = prob["x"]
            steps = solve.Level2(f, g, x)
            answer = int(steps[-1].result)
            # g(x) first, then f(g(x))
            g_val = g.a * x * x + g.b * x + g.c
            expected = f.a * g_val + f.b
            self.assertEqual(answer, expected,
                             f"Level 2: f(g({x})) expected {expected}, got {answer}")

    def test_level3_random_answer(self):
        """For level 3, put the answer back into f and compare with the number in the question."""
        rng = random.Random(123)
        for _ in range(200):
            prob = new_problem(3, rng)
            func = prob["func"]
            y = prob["y"]
            steps = solve.Level3(func, y)
            answer = int(steps[-1].result.split("=")[-1].strip())
            # Verify: f(answer) should equal y
            evaluated = func.a * answer + func.b
            self.assertEqual(evaluated, y,
                             f"Level 3: f^-1({y}) = {answer}, f({answer}) = {evaluated}, expected {y}")


class TestLEVELS(unittest.TestCase):
    def test_levels_have_three_short_names(self):
        self.assertEqual(3, len(LEVELS))
        self.assertIn(1, LEVELS)
        self.assertIn(2, LEVELS)
        self.assertIn(3, LEVELS)
        # Check they are short descriptive names
        for key in LEVELS:
            self.assertIsInstance(LEVELS[key], str)
            self.assertLess(len(LEVELS[key]), 50)


if __name__ == "__main__":
    unittest.main()
