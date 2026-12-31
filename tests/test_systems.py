import random
import unittest
from fractions import Fraction

from mathprep.systems import LEVELS, Line, System, Step, solve, new_problem


class LineStrTest(unittest.TestCase):
    def test_str_representation(self):
        cases = {
            Line(1, -1, 4): "x - y = 4",
            Line(-1, 1, 0): "-x + y = 0",
            Line(0, -2, 6): "-2y = 6",
            Line(1, 0, Fraction(-3, 2)): "x = -3/2",
        }
        for line, expected in cases.items():
            with self.subTest(line=line):
                self.assertEqual(expected, str(line))


class SolveTest(unittest.TestCase):
    def test_basic_addition(self):
        sys = System(Line(2, 3, 12), Line(4, -3, 6))
        steps = solve(sys)
        # Expected instructions according to the spec
        expected_instructions = [
            "Multiply the first equation by -1/3.",
            "Add the second equation to the first.",
            "Divide the first equation by 2.",
            "Put x = 3 into the second equation and solve for y.",
        ]
        self.assertEqual(expected_instructions, [s.instruction for s in steps])
        self.assertEqual("x = 3 and y = 2", str(steps[-1].result))

    def test_basic_subtraction(self):
        sys = System(Line(5, 2, 16), Line(2, 2, 10))
        steps = solve(sys)
        self.assertEqual("x = 2 and y = 3", str(steps[-1].result))

    def test_multiply_first(self):
        sys = System(Line(2, 1, 7), Line(3, -2, 0))
        steps = solve(sys)
        self.assertTrue(any("Multiply the first equation by" in s.instruction for s in steps))
        self.assertEqual("x = 2 and y = 3", str(steps[-1].result))

    def test_no_unique_solution_raises(self):
        sys = System(Line(1, 1, 1), Line(2, 2, 2))
        with self.assertRaises(ValueError):
            solve(sys)

    def test_random_problems(self):
        rng = random.Random(0)
        for level in LEVELS:
            for _ in range(200):
                sys = new_problem(level, rng)
                steps = solve(sys)
                # Verify number of steps
                expected_steps = 3 if level in (1, 2) else 4
                self.assertEqual(expected_steps, len(steps))
                # Verify final solution satisfies both original equations
                final = steps[-1].result
                # final is a System where first line is x = value, second line is y = value
                x_val = final.first.c
                y_val = final.second.c
                # Ensure they are whole numbers
                self.assertTrue(isinstance(x_val, (int, Fraction)) and Fraction(x_val).denominator == 1)
                self.assertTrue(isinstance(y_val, (int, Fraction)) and Fraction(y_val).denominator == 1)
                # Substitute into original equations
                for line in [sys.first, sys.second]:
                    left = line.a * x_val + line.b * y_val
                    self.assertEqual(left, line.c)
                # Verify each intermediate step also satisfies the equations
                for step in steps:
                    for line in [step.result.first, step.result.second]:
                        # treat lines with zero coefficient as valid equality
                        left = line.a * x_val + line.b * y_val
                        self.assertEqual(left, line.c)


if __name__ == "__main__":
    unittest.main()
