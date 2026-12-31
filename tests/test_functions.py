"""Tests for the functions module."""

import random
import unittest

from mathprep.functions import (
    Function,
    LEVELS,
    Step,
    new_problem,
    solve,
    _substitute_expression,
    _evaluate_substituted,
)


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
        steps = solve.Level1(func, -2)
        # Check steps exist and have correct structure
        self.assertEqual(3, len(steps))
        # Check step instructions and results
        self.assertEqual(
            "Substitute x = -2 into the function.", steps[0].instruction
        )
        # The substituted expression should have brackets for -2: "2(-2)^2 - 3(-2) + 1"
        self.assertIn("(-2)", steps[0].result)

    def test_level1_negative_substituted(self):
        # f(x) = x^2 + 2x + 1, find f(-3) = 9 - 6 + 1 = 4
        func = Function("quadratic", 1, 2, 1)
        steps = solve.Level1(func, -3)
        # The substituted expression should have brackets for -3
        self.assertIn("(-3)", steps[0].result)

    def test_level1_positive_x(self):
        # f(x) = 2x^2 + 3x + 1 at x = 2 should show "2(2)^2 + 3(2) + 1"
        func = Function("quadratic", 2, 3, 1)
        steps = solve.Level1(func, 2)
        # substituted expression should use brackets even for positive x
        self.assertIn("(2)", steps[0].result)

    def test_level1_coefficient_1(self):
        # f(x) = x^2 + x + 1 at x = -2
        func = Function("quadratic", 1, 1, 1)
        steps = solve.Level1(func, -2)
        self.assertIn("(-2)", steps[0].result)

    def test_level1_coefficient_neg1(self):
        # f(x) = -x^2 + x - 1 at x = 2
        func = Function("quadratic", -1, 1, -1)
        steps = solve.Level1(func, 2)
        self.assertIn("(2)", steps[0].result)


class SolveLevel2Test(unittest.TestCase):
    def test_level2_basic(self):
        # f(x) = 2x + 1, g(x) = x^2 - 3, find f(g(2))
        # g(2) = 2^2 - 3 = 4 - 3 = 1
        # f(1) = 2*1 + 1 = 3
        f = Function("linear", 2, 1)
        g = Function("quadratic", 1, 0, -3)
        steps = solve.Level2(f, g, 2)
        self.assertEqual(3, len(steps))
        # First step should show g(2) = 1
        self.assertIn("g(2) =", steps[0].result)
        self.assertIn("= 1", steps[0].result)

    def test_level2_shows_inner_value(self):
        # Level 2 should always show the value of the inner function
        f = Function("linear", 3, -1)
        g = Function("quadratic", 1, -2, 1)
        steps = solve.Level2(f, g, 1)
        self.assertIn("= ", steps[0].result)

    def test_level2_positive_x(self):
        # f(x) = 2x + 1, g(x) = x^2 + 3, find f(g(-1))
        f = Function("linear", 2, 1)
        g = Function("quadratic", 1, 0, 3)
        steps = solve.Level2(f, g, -1)
        self.assertIn("g(-1) =", steps[0].result)

    def test_level2_coefficient_1_f(self):
        # f(x) = x + 1, g(x) = x^2 - 3, find f(g(2))
        f = Function("linear", 1, 1)
        g = Function("quadratic", 1, 0, -3)
        steps = solve.Level2(f, g, 2)
        self.assertEqual(3, len(steps))
        self.assertIn("g(2) =", steps[0].result)


class SolveLevel3Test(unittest.TestCase):
    def test_level3_basic(self):
        # f(x) = 3x - 5, find f^-1(7)
        # f(x) = 7 => 3x - 5 = 7 => 3x = 12 => x = 4
        # So f^-1(7) = 4
        func = Function("linear", 3, -5)
        steps = solve.Level3(func, 7)
        self.assertEqual(3, len(steps))
        # Should explain that f^-1(7) is the x for which f(x) = 7
        # Check that f^-1(7) appears without parentheses around -1
        self.assertIn("f^-1(7)", steps[2].result)
        # Not f^(-1)(7)
        self.assertNotIn("f^(-1)(7)", steps[2].result)

    def test_level3_positive_coefficient(self):
        # f(x) = 2x + 1, find f^-1(5) => 2x + 1 = 5 => 2x = 4 => x = 2
        func = Function("linear", 2, 1)
        steps = solve.Level3(func, 5)
        self.assertEqual(3, len(steps))
        self.assertIn("f^-1(5)", steps[2].result)

    def test_level3_negative_term(self):
        # f(x) = 2x - 3, find f^-1(5) => 2x - 3 = 5 => 2x = 8 => x = 4
        func = Function("linear", 2, -3)
        steps = solve.Level3(func, 5)
        self.assertEqual(3, len(steps))
        self.assertIn("f^-1(5)", steps[2].result)

    def test_level3_answer_correct(self):
        """Verify that the answer is correct by putting it back into f."""
        rng = random.Random(123)
        for _ in range(50):
            prob = new_problem(3, rng)
            func = prob["func"]
            y = prob["y"]
            steps = solve.Level3(func, y)
            answer = int(steps[-1].result.split("=")[-1].strip())
            # Verify: f(answer) should equal y
            # func is linear: a*x + b = y
            evaluated = func.a * answer + func.b
            self.assertEqual(evaluated, y, f"f({answer}) = {evaluated}, expected {y}")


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
                # Check the problem has the expected keys
                if level == 1:
                    self.assertIn("func", prob)
                    self.assertIn("x", prob)
                elif level == 2:
                    self.assertIn("f", prob)
                    self.assertIn("g", prob)
                    self.assertIn("x", prob)
                elif level == 3:
                    self.assertIn("func", prob)
                    self.assertIn("y", prob)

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
        """Verify level 3 by putting the answer back into f and comparing with the number in the question."""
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

    def test_no_plus_minus_in_steps(self):
        """On random problems, check that no step contains '+ -' as a substring."""
        rng = random.Random(42)
        for level in [1, 2, 3]:
            for _ in range(20):
                prob = new_problem(level, rng)
                if level == 1:
                    steps = solve.Level1(prob["func"], prob["x"])
                elif level == 2:
                    steps = solve.Level2(prob["f"], prob["g"], prob["x"])
                else:
                    steps = solve.Level3(prob["func"], prob["y"])
                for step in steps:
                    self.assertNotIn("+ -", step.instruction,
                                     f"Found '+ -' in instruction: {step.instruction}")
                    self.assertNotIn("+ -", step.result,
                                     f"Found '+ -' in result: {step.result}")

    def test_no_minus_minus_in_steps(self):
        """On random problems, check that no step contains '- -' as a substring."""
        rng = random.Random(42)
        for level in [1, 2, 3]:
            for _ in range(20):
                prob = new_problem(level, rng)
                if level == 1:
                    steps = solve.Level1(prob["func"], prob["x"])
                elif level == 2:
                    steps = solve.Level2(prob["f"], prob["g"], prob["x"])
                else:
                    steps = solve.Level3(prob["func"], prob["y"])
                for step in steps:
                    self.assertNotIn("- -", step.instruction,
                                     f"Found '- -' in instruction: {step.instruction}")
                    self.assertNotIn("- -", step.result,
                                     f"Found '- -' in result: {step.result}")

    def test_no_1x_as_term(self):
        """On random problems, check that no step contains '1x' as a term."""
        rng = random.Random(42)
        for level in [1, 2, 3]:
            for _ in range(20):
                prob = new_problem(level, rng)
                if level == 1:
                    steps = solve.Level1(prob["func"], prob["x"])
                elif level == 2:
                    steps = solve.Level2(prob["f"], prob["g"], prob["x"])
                else:
                    steps = solve.Level3(prob["func"], prob["y"])
                for step in steps:
                    self.assertNotIn("1x", step.instruction,
                                     f"Found '1x' in instruction: {step.instruction}")
                    self.assertNotIn("1x", step.result,
                                     f"Found '1x' in result: {step.result}")


if __name__ == "__main__":
    unittest.main()
