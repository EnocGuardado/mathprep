"""Tests for the functions module."""

import random
import unittest
from mathprep.functions import Function, LEVELS, new_problem, solve


class FunctionStrTest(unittest.TestCase):
    def test_linear_format(self):
        f = Function("linear", 2, -3)
        self.assertEqual("f(x) = 2x - 3", str(f))

        f = Function("linear", 1, 5)
        self.assertEqual("f(x) = x + 5", str(f))

        f = Function("linear", -1, 2)
        self.assertEqual("f(x) = -x + 2", str(f))

        f = Function("linear", 3, 0)
        self.assertEqual("f(x) = 3x", str(f))

    def test_quadratic_format(self):
        f = Function("quadratic", 2, -3, 1)
        self.assertEqual("f(x) = 2x^2 - 3x + 1", str(f))

        f = Function("quadratic", 1, -5, 6)
        self.assertEqual("f(x) = x^2 - 5x + 6", str(f))

        f = Function("quadratic", -1, 3, -2)
        self.assertEqual("f(x) = -x^2 + 3x - 2", str(f))

        f = Function("quadratic", 2, 0, -4)
        self.assertEqual("f(x) = 2x^2 - 4", str(f))

        f = Function("quadratic", 1, 0, -4)
        self.assertEqual("f(x) = x^2 - 4", str(f))


class SolveLevel1Test(unittest.TestCase):
    def test_level1_basic(self):
        # f(x) = 2x^2 - 3x + 1, find f(-2)
        # After substituting x = -2: 2(-2)^2 - 3(-2) + 1 = 8 + 6 + 1 = 15
        func = Function("quadratic", 2, -3, 1)
        steps = solve.Level1(func, -2)  # Will need to adjust after implementing
        # Check steps exist and have correct structure
        self.assertEqual(3, len(steps))

    def test_level1_negative_substituted(self):
        # f(x) = x^2 + 2x + 1, find f(-3) = 9 - 6 + 1 = 4
        func = Function("quadratic", 1, 2, 1)
        steps = solve.Level1(func, -3)
        # The substituted expression should have brackets for -3
        # 1(-3)^2 + 2(-3) + 1
        self.assertEqual(3, len(steps))


class SolveLevel2Test(unittest.TestCase):
    def test_level2_basic(self):
        # f(x) = 2x + 1, g(x) = x^2 - 3, find f(g(2))
        # g(2) = 2^2 - 3 = 4 - 3 = 1
        # f(1) = 2*1 + 1 = 3
        from mathprep.functions import solve as func_solve
        f = Function("linear", 2, 1)
        g = Function("quadratic", 1, 0, -3)
        steps = func_solve.Level2(f, g, 2)
        self.assertEqual(3, len(steps))
        # First step should show g(2)
        # Second step should show f(g(2))


class SolveLevel3Test(unittest.TestCase):
    def test_level3_basic(self):
        # f(x) = 3x - 5, find f^-1(7)
        # f(x) = 7 => 3x - 5 = 7 => 3x = 12 => x = 4
        # So f^-1(7) = 4
        from mathprep.functions import solve as func_solve
        func = Function("linear", 3, -5)
        steps = func_solve.Level3(func, 7)
        self.assertEqual(3, len(steps))
        # Should explain that f^-1(7) is the x for which f(x) = 7


class LEVELSTest(unittest.TestCase):
    def test_levels_have_three_entries(self):
        self.assertEqual(3, len(LEVELS))
        self.assertIn(1, LEVELS)
        self.assertIn(2, LEVELS)
        self.assertIn(3, LEVELS)


class NewProblemTest(unittest.TestCase):
    def test_new_problem_never_loops_forever(self):
        rng = random.Random(42)
        for level in [1, 2, 3]:
            # Generate many problems; should not hang
            for _ in range(10):
                prob = new_problem(level, rng)
                self.assertIsNotNone(prob)

    def test_level1_problem_has_func_and_x(self):
        rng = random.Random(42)
        prob = new_problem(1, rng)
        self.assertIn("func", prob)
        self.assertIn("x", prob)

    def test_level2_problem_has_f_g_and_x(self):
        rng = random.Random(42)
        prob = new_problem(2, rng)
        self.assertIn("f", prob)
        self.assertIn("g", prob)
        self.assertIn("x", prob)

    def test_level3_problem_has_func_and_y(self):
        rng = random.Random(42)
        prob = new_problem(3, rng)
        self.assertIn("func", prob)
        self.assertIn("y", prob)


class SolveVerifiesAnswersTest(unittest.TestCase):
    """Verify that solve() actually produces the correct answer."""

    def test_level1_answer_correct(self):
        rng = random.Random(123)
        for _ in range(50):
            prob = new_problem(1, rng)
            func = prob["func"]
            x = prob["x"]
            steps = solve.Level1(func, x)
            # Last step should be the answer
            answer = int(steps[-1].result)
            # Evaluate directly
            expected = func.a * x * x + func.b * x + func.c
            self.assertEqual(answer, expected)

    def test_level2_answer_correct(self):
        rng = random.Random(123)
        for _ in range(50):
            prob = new_problem(2, rng)
            f = prob["f"]
            g = prob["g"]
            x = prob["x"]
            steps = solve.Level2(f, g, x)
            answer = int(steps[-1].result)
            # Evaluate: g(x) first, then f(g(x))
            g_val = g.a * x * x + g.b * x + g.c
            expected = f.a * g_val + f.b
            self.assertEqual(answer, expected)

    def test_level3_answer_correct(self):
        rng = random.Random(123)
        for _ in range(50):
            prob = new_problem(3, rng)
            func = prob["func"]
            y = prob["y"]
            steps = solve.Level3(func, y)
            answer = int(steps[-1].result.split("=")[-1].strip())
            # Verify: f(answer) should equal y
            # func is linear: a*x + b = y => x = (y - b) / a
            expected = (y - func.b) // func.a
            self.assertEqual(answer, expected)
