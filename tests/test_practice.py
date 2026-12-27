import unittest
from fractions import Fraction

from mathprep.practice import parse_answer


class ParseAnswerTest(unittest.TestCase):
    def test_accepts_equivalent_ways_to_write_a_number(self):
        for text in ["-1.5", "x = -3/2", "X=-1.50", " -6 / 4 ", "\u22123/2"]:
            with self.subTest(text):
                self.assertEqual(Fraction(-3, 2), parse_answer(text))

    def test_rejects_what_is_not_a_number(self):
        for text in ["", "x", "two", "3/0", "1e999999999", "2x"]:
            with self.subTest(text), self.assertRaises(ValueError):
                parse_answer(text)


if __name__ == "__main__":
    unittest.main()
