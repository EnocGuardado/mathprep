"""The web page with unit selection."""

import os
import re
import tempfile
import unittest
from html import unescape
from pathlib import Path

from fastapi.testclient import TestClient

from mathprep import web
from mathprep.functions import Composition, Evaluation, Inverse
from mathprep.functions import solve as solve_function
from mathprep.inequalities import Inequality
from mathprep.inequalities import solve as solve_inequality
from mathprep.systems import System
from mathprep.systems import solve as solve_system
from mathprep.web import app

_MESSAGES = re.compile(r'<p class="message">(.*?)</p>')


class WebUnitsTest(unittest.TestCase):
    """Same setUp and tearDown as tests/test_web.py."""

    def setUp(self) -> None:
        self._database = tempfile.TemporaryDirectory()
        os.environ["MATHPREP_DB"] = str(Path(self._database.name) / "progress.db")
        self.client = TestClient(app)

    def tearDown(self) -> None:
        del os.environ["MATHPREP_DB"]
        self._database.cleanup()

    def state(self) -> dict:
        """The server-side session for this browser."""
        return web._users[self.client.cookies["mathprep"]]

    def page(self, **params) -> str:
        """The page text, with < and > unescaped, ready to look at."""
        return unescape(self.client.get("/", params=params or None).text)

    def problem(self):
        """The current problem, whichever unit or level it is."""
        return self.state()["practice"].problem

    def messages(self, html: str) -> list[str]:
        """The feedback and revealed steps, as the page shows them."""
        return _MESSAGES.findall(html)

    def inequality_answer(self) -> str:
        """The correct answer to the current inequality, computed by code."""
        steps = solve_inequality(self.problem())
        result = steps[-1].result
        return f"x {result.sign} {result.d}"

    def system_answer(self) -> str:
        """The correct answer to the current system, computed by code."""
        steps = solve_system(self.problem())
        final = steps[-1].result
        return f"x = {final.first.c}, y = {final.second.c}"

    # -- the first page ---------------------------------------------------

    def test_the_page_first_shows_linear_equations_with_a_link(self) -> None:
        html = self.page()

        self.assertIn("<h1>Solving linear equations</h1>", html)
        self.assertIn('href="/?unit=linear-inequalities"', html)
        self.assertIn("Solving linear inequalities", html)
        self.assertNotIn("<h1>Solving linear inequalities</h1>", html)
        self.assertIn('href="/?unit=systems-of-equations"', html)
        self.assertIn("Solving systems of equations", html)

    # -- switching unit ---------------------------------------------------

    def test_linear_inequalities_shows_its_lesson_label_and_problem(self) -> None:
        html = self.page(unit="linear-inequalities")

        self.assertIn("<h1>Solving linear inequalities</h1>", html)
        self.assertIn("Answer (such as x > 4):", html)
        self.assertIsInstance(self.problem(), Inequality)

    def test_systems_of_equations_shows_its_lesson_label_and_problem(self) -> None:
        html = self.page(unit="systems-of-equations")

        self.assertIn("<h1>Solving systems of equations</h1>", html)
        self.assertIn("Answer (such as x = 3, y = 2):", html)
        self.assertIsInstance(self.problem(), System)

    # -- checking an inequality answer ------------------------------------

    def test_a_correct_inequality_answer_says_so_and_is_saved_under_its_unit(self) -> None:
        self.client.get("/", params={"unit": "linear-inequalities"})
        reply = self.inequality_answer()

        self.client.post("/answer", data={"reply": reply}, follow_redirects=False)

        html = self.page()
        self.assertEqual(["Correct!"], self.messages(html))
        self.assertEqual(
            {1: web.progress.Score(1, 1)},
            web.progress.score("linear-inequalities"),
        )
        self.assertEqual({}, web.progress.score("linear-equations"))

    def test_typing_a_number_gets_the_inequality_message_and_no_hint(self) -> None:
        self.client.get("/", params={"unit": "linear-inequalities"})

        self.client.post("/answer", data={"reply": "4"}, follow_redirects=False)

        html = self.page()
        self.assertEqual(
            ["Type an inequality, such as x > 4 or x <= -3/2."],
            self.messages(html),
        )

    # -- checking a system answer -----------------------------------------

    def test_a_correct_system_answer_says_so_and_is_saved_under_its_unit(self) -> None:
        self.client.get("/", params={"unit": "systems-of-equations"})
        reply = self.system_answer()

        self.client.post("/answer", data={"reply": reply}, follow_redirects=False)

        html = self.page()
        self.assertEqual(["Correct!"], self.messages(html))
        self.assertEqual(
            {1: web.progress.Score(1, 1)},
            web.progress.score("systems-of-equations"),
        )
        self.assertEqual({}, web.progress.score("linear-equations"))

    def test_typing_a_number_gets_the_system_message_and_no_hint(self) -> None:
        self.client.get("/", params={"unit": "systems-of-equations"})

        self.client.post("/answer", data={"reply": "4"}, follow_redirects=False)

        html = self.page()
        self.assertEqual(
            ["Type an answer like x = 3, y = 2 or (3, 2)."],
            self.messages(html),
        )

    # -- the unit survives next and level ---------------------------------

    def test_after_next_the_unit_is_still_linear_inequalities(self) -> None:
        self.client.get("/", params={"unit": "linear-inequalities"})

        self.client.post("/next", follow_redirects=False)

        self.assertIn("<h1>Solving linear inequalities</h1>", self.page())

    def test_after_a_level_link_the_unit_is_still_linear_inequalities(self) -> None:
        self.client.get("/", params={"unit": "linear-inequalities"})

        html = self.page(level=2)

        self.assertIn("<h1>Solving linear inequalities</h1>", html)

    def test_after_next_the_unit_is_still_systems(self) -> None:
        self.client.get("/", params={"unit": "systems-of-equations"})

        self.client.post("/next", follow_redirects=False)

        self.assertIn("<h1>Solving systems of equations</h1>", self.page())

    def test_after_a_level_link_the_unit_is_still_systems(self) -> None:
        self.client.get("/", params={"unit": "systems-of-equations"})

        html = self.page(level=2)

        self.assertIn("<h1>Solving systems of equations</h1>", html)

    # -- unknown unit, and choosing the current unit ----------------------

    def test_an_unknown_unit_changes_nothing(self) -> None:
        first = self.page()
        problem = self.problem()

        html = self.page(unit="not-a-unit")

        self.assertIn("<h1>Solving linear equations</h1>", html)
        self.assertNotIn("<h1>Solving linear inequalities</h1>", html)
        self.assertNotIn("<h1>Solving systems of equations</h1>", html)
        self.assertIs(problem, self.problem())
        self.assertEqual(first, html)

    def test_choosing_the_current_unit_keeps_the_problem(self) -> None:
        self.client.get("/", params={"unit": "linear-inequalities"})
        problem = self.problem()

        html = self.page(unit="linear-inequalities")

        self.assertIs(problem, self.problem())
        self.assertIn(str(problem), html)

    def test_choosing_systems_keeps_the_problem(self) -> None:
        self.client.get("/", params={"unit": "systems-of-equations"})
        problem = self.problem()

        html = self.page(unit="systems-of-equations")

        self.assertIs(problem, self.problem())
        self.assertIn(str(problem), html)

    # -- functions unit -----------------------------------------------------

    def test_functions_shows_its_lesson_label_and_problem(self) -> None:
        html = self.page(unit="functions")

        self.assertIn("<h1>Functions</h1>", html)
        self.assertIn("Answer (such as 15):", html)
        self.assertIsInstance(self.problem(), (Evaluation, Composition, Inverse))

    def test_functions_level_1_problem(self) -> None:
        html = self.page(unit="functions", level=1)

        self.assertIn("<h1>Functions</h1>", html)
        self.assertIsInstance(self.problem(), Evaluation)

    def test_functions_level_2_problem(self) -> None:
        html = self.page(unit="functions", level=2)

        self.assertIn("<h1>Functions</h1>", html)
        self.assertIsInstance(self.problem(), Composition)

    def test_functions_level_3_problem(self) -> None:
        html = self.page(unit="functions", level=3)

        self.assertIn("<h1>Functions</h1>", html)
        self.assertIsInstance(self.problem(), Inverse)

    def test_a_correct_functions_answer_says_so_and_is_saved_under_its_unit(self) -> None:
        self.client.get("/", params={"unit": "functions", "level": 1})
        # The answer is the last step's result
        practice = self.state()["practice"]
        steps = solve_function(practice.problem)
        answer = str(steps[-1].result)

        self.client.post("/answer", data={"reply": answer}, follow_redirects=False)

        html = self.page()
        self.assertEqual(["Correct!"], self.messages(html))
        self.assertEqual(
            {1: web.progress.Score(1, 1)},
            web.progress.score("functions"),
        )
        self.assertEqual({}, web.progress.score("linear-equations"))

    def test_typing_non_number_gets_functions_message_and_no_hint(self) -> None:
        self.client.get("/", params={"unit": "functions", "level": 1})

        self.client.post("/answer", data={"reply": "abc"}, follow_redirects=False)

        html = self.page()
        self.assertEqual(
            ["Type a number, such as 4, -1.5 or 3/2."],
            self.messages(html),
        )

    def test_after_next_the_unit_is_still_functions(self) -> None:
        self.client.get("/", params={"unit": "functions"})

        self.client.post("/next", follow_redirects=False)

        self.assertIn("<h1>Functions</h1>", self.page())

    def test_after_a_level_link_the_unit_is_still_functions(self) -> None:
        self.client.get("/", params={"unit": "functions"})

        html = self.page(level=2)

        self.assertIn("<h1>Functions</h1>", html)

    def test_functions_help_reveals_one_step_at_a_time(self) -> None:
        self.client.get("/", params={"unit": "functions", "level": 1})
        practice = self.state()["practice"]
        steps = solve_function(practice.problem)

        self.client.post("/help", follow_redirects=False)
        self.assertEqual([f"Hint: {steps[0].instruction}"], self.messages(self.page()))

        self.client.post("/help", follow_redirects=False)
        self.assertEqual(
            [f"Hint: {steps[0].instruction}", f"That gives {steps[0].result}. Next: {steps[1].instruction}"],
            self.messages(self.page()),
        )

        self.client.post("/help", follow_redirects=False)
        self.assertEqual(
            [
                f"Hint: {steps[0].instruction}",
                f"That gives {steps[0].result}. Next: {steps[1].instruction}",
                f"That gives {steps[1].result}. Next: {steps[2].instruction}",
            ],
            self.messages(self.page()),
        )

        self.client.post("/help", follow_redirects=False)
        self.assertEqual(
            [
                f"Hint: {steps[0].instruction}",
                f"That gives {steps[0].result}. Next: {steps[1].instruction}",
                f"That gives {steps[1].result}. Next: {steps[2].instruction}",
                f"That gives {steps[-1].result}.",
            ],
            self.messages(self.page()),
        )


if __name__ == "__main__":
    unittest.main()
