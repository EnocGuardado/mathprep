import unittest
from fractions import Fraction

from mathprep.linear import Equation
from mathprep.practice import Practice, parse_answer


class ParseAnswerTest(unittest.TestCase):
    def test_accepts_equivalent_ways_to_write_a_number(self):
        for text in ["-1.5", "x = -3/2", "X=-1.50", " -6 / 4 ", "\u22123/2"]:
            with self.subTest(text):
                self.assertEqual(Fraction(-3, 2), parse_answer(text))

    def test_rejects_what_is_not_a_number(self):
        for text in ["", "x", "two", "3/0", "1e999999999", "2x"]:
            with self.subTest(text), self.assertRaises(ValueError):
                parse_answer(text)


class PracticeTest(unittest.TestCase):
    def test_grades_the_answer(self):
        practice = Practice(Equation(2, 3, 0, 11))

        self.assertTrue(practice.is_correct("x = 4"))
        self.assertFalse(practice.is_correct("7"))

    def test_help_reveals_one_step_at_a_time(self):
        practice = Practice(Equation(2, 3, 0, 11))

        self.assertEqual("Hint: Subtract 3 from both sides.", practice.next_help())
        self.assertFalse(practice.solution_shown)
        self.assertEqual("That gives 2x = 8. Next: Divide both sides by 2.", practice.next_help())
        self.assertFalse(practice.solution_shown)
        self.assertEqual("That gives x = 4.", practice.next_help())
        self.assertTrue(practice.solution_shown)


if __name__ == "__main__":
    unittest.main()
