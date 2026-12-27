import random
import unittest
from fractions import Fraction

from mathprep.linear import Equation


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


if __name__ == "__main__":
    unittest.main()
