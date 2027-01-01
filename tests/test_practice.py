import unittest
from fractions import Fraction

from mathprep.functions import Composition, Evaluation, Inverse, Polynomial
from mathprep.inequalities import Inequality
from mathprep.linear import Equation
from mathprep.practice import Practice, parse_answer, parse_inequality, parse_quadratic, parse_system
from mathprep.quadratics import Quadratic
from mathprep.systems import Line, System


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
        self.assertEqual(
            "That gives -2x < 8. Next: Divide both sides by -2, reversing the inequality sign.",
            practice.next_help(),
        )
        self.assertFalse(practice.solution_shown)
        self.assertEqual("That gives x > -4.", practice.next_help())
        self.assertTrue(practice.solution_shown)


class ParseSystemTest(unittest.TestCase):
    def test_accepts_valid_system_answers(self):
        cases = [
            ("x = 3, y = 2", (Fraction(3), Fraction(2))),
            ("y = 2, x = 3", (Fraction(3), Fraction(2))),
            ("x=3 and y=2", (Fraction(3), Fraction(2))),
            ("y=2 and x=3", (Fraction(3), Fraction(2))),
            ("x=3;y=2", (Fraction(3), Fraction(2))),
            ("y=2;x=3", (Fraction(3), Fraction(2))),
            ("(3, 2)", (Fraction(3), Fraction(2))),
            ("( -2, 5 )", (Fraction(-2), Fraction(5))),
            ("x = -3/2, y = 5", (Fraction(-3, 2), Fraction(5))),
            ("y = -1.5, x = 2", (Fraction(2), Fraction(-3, 2))),
        ]
        for text, expected in cases:
            with self.subTest(text):
                self.assertEqual(expected, parse_system(text))

    def test_rejects_invalid_system_answers(self):
        for text in ["", "x = 3", "y = 2", "x = 3 y = 2", "3, 2", "x=3,y", "(3)", "x=3,y=2,z=1"]:
            with self.subTest(text), self.assertRaises(ValueError):
                parse_system(text)


class SystemPracticeTest(unittest.TestCase):
    def test_grades_system_answer(self):
        # System: 2x + 3y = 12, 4x - 3y = 6 -> solution x=3, y=2
        system = System(Line(2, 3, 12), Line(4, -3, 6))
        practice = Practice(system)

        self.assertTrue(practice.is_correct("x = 3, y = 2"))
        self.assertTrue(practice.is_correct("y = 2, x = 3"))
        self.assertTrue(practice.is_correct("x=3 and y=2"))
        self.assertTrue(practice.is_correct("(3, 2)"))
        self.assertFalse(practice.is_correct("x = 2, y = 3"))
        self.assertFalse(practice.is_correct("x = 3, y = 3"))

    def test_system_is_correct_raises_valueerror(self):
        system = System(Line(2, 3, 12), Line(4, -3, 6))
        practice = Practice(system)
        for text in ["3", "x = 3", "y = 2", "", "x=3,y"]:
            with self.subTest(text):
                with self.assertRaises(ValueError):
                    practice.is_correct(text)

    def test_system_help_reveals_one_step_at_a_time(self):
        system = System(Line(2, 3, 12), Line(4, -3, 6))
        practice = Practice(system)

        self.assertEqual("Hint: Add the second equation to the first.", practice.next_help())
        self.assertFalse(practice.solution_shown)
        self.assertEqual(
            "That gives 6x = 18 and 4x - 3y = 6. Next: Divide the first equation by 6.",
            practice.next_help(),
        )
        self.assertFalse(practice.solution_shown)
        self.assertEqual(
            "That gives x = 3 and 4x - 3y = 6. Next: Put x = 3 into the second equation and solve for y.",
            practice.next_help(),
        )
        self.assertFalse(practice.solution_shown)
        self.assertEqual("That gives x = 3 and y = 2.", practice.next_help())
        self.assertTrue(practice.solution_shown)


class ParseQuadraticTest(unittest.TestCase):
    def test_accepts_valid_quadratic_answers(self):
        cases = [
            ("x = -3 or x = -2", (Fraction(-3), Fraction(-2))),
            ("x = -2 or x = -3", (Fraction(-3), Fraction(-2))),
            ("x=-3,x=-2", (Fraction(-3), Fraction(-2))),
            ("x = -3, x = -2", (Fraction(-3), Fraction(-2))),
            ("x = -3; x = -2", (Fraction(-3), Fraction(-2))),
            ("x = -3 and x = -2", (Fraction(-3), Fraction(-2))),
            ("-3, -2", (Fraction(-3), Fraction(-2))),
            ("-2, -3", (Fraction(-3), Fraction(-2))),
            ("-3; -2", (Fraction(-3), Fraction(-2))),
            ("-3 and -2", (Fraction(-3), Fraction(-2))),
            ("-3 or -2", (Fraction(-3), Fraction(-2))),
            ("x = 1/2 or x = -3", (Fraction(-3), Fraction(1, 2))),
            ("x = -3 or x = 1/2", (Fraction(-3), Fraction(1, 2))),
            ("-3, 1/2", (Fraction(-3), Fraction(1, 2))),
            ("-3, -1/2", (Fraction(-3), Fraction(-1, 2))),
            ("x = -3.0 or x = -2.0", (Fraction(-3), Fraction(-2))),
            ("-3.0, -2.0", (Fraction(-3), Fraction(-2))),
            ("x = 0 or x = 5", (Fraction(0), Fraction(5))),
            ("0, 5", (Fraction(0), Fraction(5))),
            ("x = -4/3 or x = 2", (Fraction(-4, 3), Fraction(2))),
            ("-4/3, 2", (Fraction(-4, 3), Fraction(2))),
        ]
        for text, expected in cases:
            with self.subTest(text):
                self.assertEqual(expected, parse_quadratic(text))

    def test_rejects_invalid_quadratic_answers(self):
        for text in ["", "x = 3", "3", "x", "x = 3 y = 2", "x=3,y", "(3)", "x=3,y=2,z=1", "3/0", "two"]:
            with self.subTest(text), self.assertRaises(ValueError):
                parse_quadratic(text)


class QuadraticPracticeTest(unittest.TestCase):
    def test_grades_quadratic_answer_level_1(self):
        # x^2 + 5x = 0 -> roots -5, 0
        quad = Quadratic(1, 5, 0)
        practice = Practice(quad)

        self.assertTrue(practice.is_correct("x = -5 or x = 0"))
        self.assertTrue(practice.is_correct("x = 0 or x = -5"))
        self.assertTrue(practice.is_correct("-5, 0"))
        self.assertTrue(practice.is_correct("0, -5"))
        self.assertTrue(practice.is_correct("-5 and 0"))
        self.assertTrue(practice.is_correct("0 and -5"))
        self.assertFalse(practice.is_correct("x = 5 or x = 0"))
        for text in ["-5", "0", "x = -5", "x = 0"]:
            with self.subTest(text):
                with self.assertRaises(ValueError) as cm:
                    practice.is_correct(text)
                self.assertEqual(
                    "There are two solutions. Type both, such as x = -3 or x = -2.",
                    str(cm.exception),
                )

    def test_grades_quadratic_answer_level_2(self):
        # x^2 + 5x + 6 = 0 -> roots -3, -2
        quad = Quadratic(1, 5, 6)
        practice = Practice(quad)

        self.assertTrue(practice.is_correct("x = -3 or x = -2"))
        self.assertTrue(practice.is_correct("-3, -2"))
        self.assertTrue(practice.is_correct("-2, -3"))
        self.assertFalse(practice.is_correct("x = 3 or x = 2"))
        for text in ["-3", "-2", "x = -3", "x = -2"]:
            with self.subTest(text):
                with self.assertRaises(ValueError) as cm:
                    practice.is_correct(text)
                self.assertEqual(
                    "There are two solutions. Type both, such as x = -3 or x = -2.",
                    str(cm.exception),
                )

    def test_grades_quadratic_answer_level_3(self):
        # 2x^2 + 7x + 3 = 0 -> roots -3, -1/2
        quad = Quadratic(2, 7, 3)
        practice = Practice(quad)

        self.assertTrue(practice.is_correct("x = -3 or x = -1/2"))
        self.assertTrue(practice.is_correct("-3, -1/2"))
        self.assertTrue(practice.is_correct("-1/2, -3"))
        self.assertTrue(practice.is_correct("x = -1/2 or x = -3"))
        self.assertFalse(practice.is_correct("x = 3 or x = 1/2"))
        for text in ["-3", "-1/2", "x = -3", "x = -1/2"]:
            with self.subTest(text):
                with self.assertRaises(ValueError) as cm:
                    practice.is_correct(text)
                self.assertEqual(
                    "There are two solutions. Type both, such as x = -3 or x = -2.",
                    str(cm.exception),
                )

    def test_quadratic_is_correct_raises_valueerror_on_bad_input(self):
        quad = Quadratic(1, 5, 6)
        practice = Practice(quad)
        for text in ["", "x", "two", "3/0"]:
            with self.subTest(text):
                with self.assertRaises(ValueError):
                    practice.is_correct(text)

    def test_quadratic_is_correct_raises_valueerror_for_single_solution(self):
        quad = Quadratic(1, 5, 6)
        practice = Practice(quad)
        for text in ["-3", "-2", "x = -3", "x = -2"]:
            with self.subTest(text):
                with self.assertRaises(ValueError) as cm:
                    practice.is_correct(text)
                self.assertEqual(
                    "There are two solutions. Type both, such as x = -3 or x = -2.",
                    str(cm.exception),
                )

    def test_quadratic_help_reveals_one_step_at_a_time(self):
        quad = Quadratic(1, 5, 6)
        practice = Practice(quad)

        self.assertEqual("Hint: Factor the quadratic.", practice.next_help())
        self.assertFalse(practice.solution_shown)
        self.assertEqual("That gives (x + 3)(x + 2) = 0. Next: Set each factor equal to zero.", practice.next_help())
        self.assertFalse(practice.solution_shown)
        self.assertEqual("That gives x + 3 = 0 or x + 2 = 0. Next: Solve for x.", practice.next_help())
        self.assertFalse(practice.solution_shown)
        self.assertEqual("That gives x = -3 or x = -2.", practice.next_help())
        self.assertTrue(practice.solution_shown)


class FunctionsPracticeTest(unittest.TestCase):
    def test_grades_evaluation_answer(self):
        # f(x) = 2x^2 + 3x + 1. Find f(2). Answer: 15
        f = Polynomial(2, 3, 1)
        practice = Practice(Evaluation(f, 2))

        for text in ["15", " 15 ", "15.0", "30/2"]:
            with self.subTest(text):
                self.assertTrue(practice.is_correct(text))
        for text in ["14", "-15"]:
            with self.subTest(text):
                self.assertFalse(practice.is_correct(text))

    def test_grades_composition_answer(self):
        # f(x) = 2x + 1, g(x) = x^2 - 3. Find f(g(2)). Answer: 3
        f = Polynomial(0, 2, 1)
        g = Polynomial(1, 0, -3)
        practice = Practice(Composition(f, g, 2))

        self.assertTrue(practice.is_correct("3"))
        self.assertFalse(practice.is_correct("1"))  # g(2) = 1

    def test_grades_inverse_answer(self):
        # f(x) = 3x - 5. Find f^-1(7). Answer: 4
        f = Polynomial(0, 3, -5)
        practice = Practice(Inverse(f, 7))

        for text in ["4", "x = 4"]:
            with self.subTest(text):
                self.assertTrue(practice.is_correct(text))
        self.assertFalse(practice.is_correct("16"))  # f(7) = 16

    def test_functions_is_correct_raises_valueerror_on_bad_input(self):
        f = Polynomial(0, 3, -5)
        practice = Practice(Inverse(f, 7))
        for text in ["", "abc", "x"]:
            with self.subTest(text):
                with self.assertRaises(ValueError) as cm:
                    practice.is_correct(text)
                self.assertEqual("Type a number, such as 4, -1.5 or 3/2.", str(cm.exception))

    def test_inverse_help_reveals_one_step_at_a_time(self):
        f = Polynomial(0, 3, -5)
        practice = Practice(Inverse(f, 7))

        self.assertEqual(
            "Hint: f^-1(7) is the x for which f(x) = 7. Write that equation.",
            practice.next_help(),
        )
        self.assertFalse(practice.solution_shown)
        self.assertEqual(
            "That gives 3x - 5 = 7. Next: Add 5 to both sides.",
            practice.next_help(),
        )
        self.assertFalse(practice.solution_shown)
        self.assertEqual(
            "That gives 3x = 12. Next: Divide both sides by 3.",
            practice.next_help(),
        )
        self.assertFalse(practice.solution_shown)
        self.assertEqual("That gives x = 4.", practice.next_help())
        self.assertTrue(practice.solution_shown)


if __name__ == "__main__":
    unittest.main()
