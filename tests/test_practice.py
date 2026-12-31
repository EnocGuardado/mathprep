import unittest
from fractions import Fraction

from mathprep.linear import Equation
from mathprep.inequalities import Inequality
from mathprep.systems import System, Line
from mathprep.practice import Practice, parse_answer, parse_inequality, parse_system


class ParseAnswerTest(unittest.TestCase):
    def test_accepts_equivalent_ways_to_write_a_number(self):
        for text in ["-1.5", "x = -3/2", "X=-1.50", " -6 / 4 ", "\u22123/2"]:
            with self.subTest(text):
                self.assertEqual(Fraction(-3, 2), parse_answer(text))

    def test_rejects_what_is_not_a_number(self):
        for text in ["", "x", "two", "3/0", "1e999999999", "2x"]:
            with self.subTest(text), self.assertRaises(ValueError):
                parse_answer(text)


class ParseInequalityTest(unittest.TestCase):
    def test_accepts_valid_inequalities(self):
        cases = [
            ("x > -4", (">", Fraction(-4))),
            ("-4 < x", (">", Fraction(-4))),
            ("X >= 3/2", (">=", Fraction(3, 2))),
            ("3/2 <= X", (">=", Fraction(3, 2))),
            ("x < 0", ("<", Fraction(0))),
            ("0 > x", ("<", Fraction(0))),
            ("x \u2264 5", ("<=", Fraction(5))),
            ("x \u2265 -2", (">=", Fraction(-2))),
            ("-2 \u2264 x", (">=", Fraction(-2))),
        ]
        for text, expected in cases:
            with self.subTest(text):
                self.assertEqual(expected, parse_inequality(text))

    def test_rejects_invalid_inequalities(self):
        for text in ["4", "x = 4", "2x > 4", "", "x", "x >> 4", "x =< 4"]:
            with self.subTest(text), self.assertRaises(ValueError):
                parse_inequality(text)


class PracticeTest(unittest.TestCase):
    def test_grades_the_answer(self):
        practice = Practice(Equation(2, 3, 0, 11))

        self.assertTrue(practice.is_correct("x = 4"))
        self.assertFalse(practice.is_correct("7"))

    def test_grades_inequality_answer(self):
        practice = Practice(Inequality(-2, 3, 0, 11, "<"))

        self.assertTrue(practice.is_correct("x > -4"))
        self.assertTrue(practice.is_correct("-4 < x"))
        self.assertFalse(practice.is_correct("x < -4"))
        self.assertFalse(practice.is_correct("x >= -4"))
        self.assertFalse(practice.is_correct("x > 4"))

    def test_inequality_is_correct_raises_valueerror(self):
        practice = Practice(Inequality(-2, 3, 0, 11, "<"))
        for text in ["4", "x = 4", ""]:
            with self.subTest(text):
                with self.assertRaises(ValueError):
                    practice.is_correct(text)

    def test_help_reveals_one_step_at_a_time(self):
        practice = Practice(Equation(2, 3, 0, 11))

        self.assertEqual("Hint: Subtract 3 from both sides.", practice.next_help())
        self.assertFalse(practice.solution_shown)
        self.assertEqual("That gives 2x = 8. Next: Divide both sides by 2.", practice.next_help())
        self.assertFalse(practice.solution_shown)
        self.assertEqual("That gives x = 4.", practice.next_help())
        self.assertTrue(practice.solution_shown)

    def test_inequality_help_reveals_one_step_at_a_time(self):
        practice = Practice(Inequality(-2, 3, 0, 11, "<"))

        self.assertEqual("Hint: Subtract 3 from both sides.", practice.next_help())
        self.assertFalse(practice.solution_shown)
        self.assertEqual("That gives -2x < 8. Next: Divide both sides by -2, reversing the inequality sign.", practice.next_help())
        self.assertFalse(practice.solution_shown)
        self.assertEqual("That gives x > -4.", practice.next_help())
        self.assertTrue(practice.solution_shown)


if __name__ == "__main__":
    unittest.main()
