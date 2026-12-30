import random
import unittest
from fractions import Fraction

from mathprep.inequalities import LEVELS, Inequality, new_problem, solve


class InequalityStrTest(unittest.TestCase):
    def test_str_formats_correctly(self):
        cases = {
            Inequality(2, 3, 0, 11, "<"): "2x + 3 < 11",
            Inequality(1, -4, 0, 2, ">="): "x - 4 >= 2",
            Inequality(-1, 0, 3, -8, "<="): "-x <= 3x - 8",
            Inequality(1, 0, 0, Fraction(-3, 2), ">"): "x > -3/2",
            Inequality(0, 5, 2, 0, "<"): "5 < 2x",
        }
        for ineq, text in cases.items():
            with self.subTest(text=text):
                self.assertEqual(text, str(ineq))


class SolveInequalityTest(unittest.TestCase):
    def test_exact_steps(self):
        # -2x + 3 < 11  =>  x > -4
        steps = solve(Inequality(-2, 3, 0, 11, "<"))
        self.assertEqual(
            [
                "Subtract 3 from both sides.",
                "Divide both sides by -2, reversing the inequality sign.",
            ],
            [s.instruction for s in steps],
        )
        # final result should be x > -4
        self.assertEqual(str(steps[-1].result), "x > -4")

    def test_sign_not_changed_when_dividing_by_positive(self):
        steps = solve(Inequality(2, -3, 0, 7, ">"))
        # 2x - 3 > 7 -> 2x > 10 -> x > 5
        self.assertIn("Divide both sides by 2.", [s.instruction for s in steps])
        self.assertEqual(str(steps[-1].result), "x > 5")

    def test_random_problems_preserve_truth(self):
        rng = random.Random(0)
        for level in LEVELS:
            for _ in range(200):
                prob = new_problem(level, rng)
                # test each integer x in range -30..30
                for x in range(-30, 31):
                    # evaluate original inequality
                    left = prob.a * x + prob.b
                    right = prob.c * x + prob.d
                    if prob.sign == "<":
                        original = left < right
                    elif prob.sign == ">":
                        original = left > right
                    elif prob.sign == "<=":
                        original = left <= right
                    else:
                        original = left >= right
                    # each step must have same truth value as original
                    for step in solve(prob):
                        lhs = step.result.a * x + step.result.b
                        rhs = step.result.c * x + step.result.d
                        if step.result.sign == "<":
                            step_truth = lhs < rhs
                        elif step.result.sign == ">":
                            step_truth = lhs > rhs
                        elif step.result.sign == "<=":
                            step_truth = lhs <= rhs
                        else:
                            step_truth = lhs >= rhs
                        self.assertEqual(
                            original,
                            step_truth,
                            f"Level {level}, prob {prob}, step {step.instruction}, x={x}",
                        )

    def test_step_counts_increase_with_level(self):
        rng = random.Random(1)
        for level in LEVELS:
            for _ in range(200):
                prob = new_problem(level, rng)
                self.assertEqual(level, len(solve(prob)), str(prob))


if __name__ == "__main__":
    unittest.main()
