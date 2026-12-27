import random
import unittest
from fractions import Fraction

from mathprep.linear import Equation, solve


class EquationTest(unittest.TestCase):
    def test_is_written_the_way_a_textbook_writes_it(self):
        cases = {
            Equation(2, 3, 0, 11): "2x + 3 = 11",
            Equation(1, -4, 0, 2): "x - 4 = 2",
            Equation(-1, 0, 3, -8): "-x = 3x - 8",
            Equation(1, 0, 0, Fraction(-3, 2)): "x = -3/2",
            Equation(0, 5, 2, 0): "5 = 2x",
        }
        for equation, text in cases.items():
            with self.subTest(text):
                self.assertEqual(text, str(equation))


class SolveTest(unittest.TestCase):
    def test_shows_each_step_in_order(self):
        steps = solve(Equation(5, 3, 2, 15))

        self.assertEqual(
            [
                ("Subtract 2x from both sides.", "3x + 3 = 15"),
                ("Subtract 3 from both sides.", "3x = 12"),
                ("Divide both sides by 3.", "x = 4"),
            ],
            [(step.instruction, str(step.result)) for step in steps],
        )

    def test_adds_when_the_term_is_negative(self):
        steps = solve(Equation(1, -4, -2, 5))

        self.assertEqual(
            ["Add 2x to both sides.", "Add 4 to both sides.", "Divide both sides by 3."],
            [step.instruction for step in steps],
        )


if __name__ == "__main__":
    unittest.main()
