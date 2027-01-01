"""Tests for the functions module."""

import random
import unittest
from pathlib import Path

from mathprep.functions import Composition, Evaluation, Inverse, Polynomial, new_problem, solve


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


class CompositionStrTest(unittest.TestCase):
    def test_str_representation(self):
        comp = Composition(Polynomial(0, 2, 1), Polynomial(1, 0, -3), 2)
        self.assertEqual(
            "f(x) = 2x + 1, g(x) = x^2 - 3. Find f(g(2)).",
            str(comp),
        )

        comp2 = Composition(Polynomial(0, -1, 4), Polynomial(1, -5, 0), 3)
        self.assertEqual(
            "f(x) = -x + 4, g(x) = x^2 - 5x. Find f(g(3)).",
            str(comp2),
        )


class SolveCompositionTest(unittest.TestCase):
    def test_f_2x_plus_1_g_x2_minus_3_at_2(self):
        # f(x) = 2x + 1, g(x) = x^2 - 3. Find f(g(2)).
        comp = Composition(Polynomial(0, 2, 1), Polynomial(1, 0, -3), 2)
        steps = solve(comp)

        expected = [
            ("Start inside: substitute 2 for x in g(x).", "g(2) = (2)^2 - 3"),
            ("Work out g(2).", "g(2) = 1"),
            ("Substitute 1 for x in f(x).", "f(1) = 2(1) + 1"),
            ("Work out f(1).", "3"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])

    def test_f_minus_x_plus_4_g_x2_minus_5x_at_3(self):
        # f(x) = -x + 4, g(x) = x^2 - 5x. Find f(g(3)).
        comp = Composition(Polynomial(0, -1, 4), Polynomial(1, -5, 0), 3)
        steps = solve(comp)

        expected = [
            ("Start inside: substitute 3 for x in g(x).", "g(3) = (3)^2 - 5(3)"),
            ("Work out g(3).", "g(3) = -6"),
            ("Substitute -6 for x in f(x).", "f(-6) = -(-6) + 4"),
            ("Work out f(-6).", "10"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])


class NewProblemLevel2Test(unittest.TestCase):
    def test_level_2_constraints_and_answer(self):
        rng = random.Random(123)
        for _ in range(200):
            comp = new_problem(2, rng)

            # f is linear (a=0)
            self.assertEqual(comp.f.a, 0, "f should be linear (a=0)")
            self.assertNotEqual(comp.f.b, 0, "f should have non-zero linear coefficient")

            # g has an x^2 term (a != 0)
            self.assertNotEqual(comp.g.a, 0, "g should have x^2 term (a != 0)")

            # x is never 0
            self.assertNotEqual(comp.x, 0, "x should not be zero")

            # Compute g(x) and answer from coefficients directly (not using evaluate/answer)
            x = comp.x
            gx = comp.g.a * x * x + comp.g.b * x + comp.g.c
            self.assertGreaterEqual(gx, -100)
            self.assertLessEqual(gx, 100)

            # f is linear: f(y) = f.b * y + f.c (since f.a = 0)
            ans = comp.f.b * gx + comp.f.c
            self.assertGreaterEqual(ans, -100)
            self.assertLessEqual(ans, 100)

            # Verify the solve steps produce the correct answer
            steps = solve(comp)
            self.assertEqual(str(ans), steps[-1].result)


class InverseStrTest(unittest.TestCase):
    def test_str_representation(self):
        # f(x) = 3x - 5. Find f^-1(7).
        inv1 = Inverse(Polynomial(0, 3, -5), 7)
        self.assertEqual("f(x) = 3x - 5. Find f^-1(7).", str(inv1))

        # f(x) = -2x + 1. Find f^-1(9).
        inv2 = Inverse(Polynomial(0, -2, 1), 9)
        self.assertEqual("f(x) = -2x + 1. Find f^-1(9).", str(inv2))


class SolveInverseTest(unittest.TestCase):
    def test_f_3x_minus_5_inverse_7(self):
        # f(x) = 3x - 5. Find f^-1(7).
        inv = Inverse(Polynomial(0, 3, -5), 7)
        steps = solve(inv)

        expected = [
            ("f^-1(7) is the x for which f(x) = 7. Write that equation.", "3x - 5 = 7"),
            ("Add 5 to both sides.", "3x = 12"),
            ("Divide both sides by 3.", "x = 4"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])

    def test_f_minus_2x_plus_1_inverse_9(self):
        # f(x) = -2x + 1. Find f^-1(9).
        inv = Inverse(Polynomial(0, -2, 1), 9)
        steps = solve(inv)

        expected = [
            ("f^-1(9) is the x for which f(x) = 9. Write that equation.", "-2x + 1 = 9"),
            ("Subtract 1 from both sides.", "-2x = 8"),
            ("Divide both sides by -2.", "x = -4"),
        ]
        self.assertEqual(expected, [(s.instruction, s.result) for s in steps])


class NewProblemLevel3Test(unittest.TestCase):
    def test_level_3_constraints_and_answer(self):
        rng = random.Random(999)
        for _ in range(200):
            inv = new_problem(3, rng)

            # f is linear (a=0)
            self.assertEqual(inv.f.a, 0, "f should be linear (a=0)")
            # number in front of x is not 0, 1 or -1
            self.assertNotEqual(inv.f.b, 0, "b should not be 0")
            self.assertNotEqual(abs(inv.f.b), 1, "b should not be 1 or -1")
            # number after it is not 0
            self.assertNotEqual(inv.f.c, 0, "c should not be 0")

            # The answer x must be a whole number from -10 to 10
            # Read the answer from the last step
            steps = solve(inv)
            last_result = steps[-1].result  # "x = 4"
            x = int(last_result.split("=")[1].strip())
            self.assertGreaterEqual(x, -10)
            self.assertLessEqual(x, 10)

            # Put x into f and compare with y
            self.assertEqual(inv.f.b * x + inv.f.c, inv.y)


class LessonExampleTest(unittest.TestCase):
    """The worked examples in the lesson must match what the code produces."""

    def test_lesson_examples_match_solve_output(self):
        """Read the lesson and verify each level's equation and every solve() step result appears in the text."""
        lesson_path = Path(__file__).parent.parent / "lessons" / "algebra-1" / "functions.md"
        lesson_text = lesson_path.read_text()

        # Level 1: f(x) = 2x^2 + 3x + 1. Find f(2).
        eval1 = Evaluation(Polynomial(2, 3, 1), 2)
        steps = solve(eval1)
        self.assertIn(str(eval1), lesson_text, "Level 1 equation not found in lesson")
        for step in steps:
            self.assertIn(step.result, lesson_text, f"Level 1 step result not found: {step.result}")

        # Level 2: f(x) = 2x + 1, g(x) = x^2 - 3. Find f(g(2)).
        comp = Composition(Polynomial(0, 2, 1), Polynomial(1, 0, -3), 2)
        steps = solve(comp)
        self.assertIn(str(comp), lesson_text, "Level 2 equation not found in lesson")
        for step in steps:
            self.assertIn(step.result, lesson_text, f"Level 2 step result not found: {step.result}")

        # Level 3: f(x) = 3x - 5. Find f^-1(7).
        inv = Inverse(Polynomial(0, 3, -5), 7)
        steps = solve(inv)
        self.assertIn(str(inv), lesson_text, "Level 3 equation not found in lesson")
        for step in steps:
            self.assertIn(step.result, lesson_text, f"Level 3 step result not found: {step.result}")


if __name__ == "__main__":
    unittest.main()
