"""The web page: one lesson, one problem, check, help, next."""

import re
import unittest

from fastapi.testclient import TestClient
from httpx2 import Response

from mathprep.linear import Equation, solve
from mathprep.web import app

_PROBLEM = re.compile(r'class="problem">([^<]*)</span>')


def _problem(html: str) -> Equation:
    """The problem shown on the page, read back as an Equation."""
    return str(_PROBLEM.search(html)[1])


def _messages(html: str) -> list[str]:
    return re.findall(r'<p class="message">(.*?)</p>', html)


def _shown_steps(html: str) -> list[str]:
    return [line for line in html.splitlines() if line.startswith("<li>")]


def _steps_of(equation: Equation) -> list[str]:
    return [f"{step.result}" for step in solve(equation)]


class WebTest(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def answer_of(self, html: str) -> str:
        """The answer to the problem on the page, computed by code."""
        return str(solve(_problem(html))[-1].result.d)

    def wrong_answer_of(self, html: str) -> str:
        answer = int(self.answer_of(html))
        return str(answer + 1 if answer < 10 else answer - 1)

    # -- lesson ------------------------------------------------------------

    def test_shows_the_lesson_with_its_table(self) -> None:
        html = self.client.get("/").text

        self.assertIn("<h1>Solving linear equations</h1>", html)
        self.assertIn("<table>", html)

    def test_offers_the_lesson_as_markdown(self) -> None:
        response = self.client.get("/lesson")

        self.assertEqual(200, response.status_code)
        self.assertTrue(response.text.startswith("# Solving linear equations"))

    # -- one problem -------------------------------------------------------

    def test_shows_one_problem_with_check_and_help(self) -> None:
        html = self.client.get("/").text

        self.assertTrue(_PROBLEM.search(html))
        self.assertEqual([], _messages(html))
        self.assertIn('action="/answer"', html)
        self.assertIn('action="/help"', html)

    def test_every_new_visit_gets_a_fresh_problem(self) -> None:
        first = _problem(self.client.get("/").text)
        second = _problem(self.client.get("/").text)

        self.assertNotEqual(first, second)

    # -- checking an answer ------------------------------------------------

    def test_correct_answer_says_so_and_offers_the_next_problem(self) -> None:
        page = self.client.get("/")
        answer = self.answer_of(page.text)

        response = self.client.post("/answer", data={"reply": f"x = {answer}"})

        self.assertEqual(303, response.status_code)
        html = self.client.get("/").text
        self.assertEqual(["Correct!"], _messages(html))
        self.assertNotIn('action="/answer"', html)
        self.assertIn('action="/next"', html)
        self.assertIn("Next problem", html)

    def test_wrong_answer_gets_a_hint_kept_for_the_next_visit(self) -> None:
        page = self.client.get("/")
        wrong = self.wrong_answer_of(page.text)

        self.client.post("/answer", data={"reply": wrong})
        html = self.client.get("/").text

        self.assertEqual(1, len(_messages(html)))
        self.assertIn("Not yet.", _messages(html)[0])
        self.assertIn('action="/answer"', html)

    def test_unreadable_answer_is_reported_without_hinting(self) -> None:
        page = self.client.get("/")

        self.client.post("/answer", data={"reply": "two"})
        html = self.client.get("/").text

        self.assertEqual(["Type a number, such as 4, -1.5 or 3/2."], _messages(html))

    def test_the_finished_problem_stays_until_the_next_one_is_asked_for(self) -> None:
        page = self.client.get("/")
        problem, answer = _problem(page.text), self.answer_of(page.text)

        self.client.post("/answer", data={"reply": answer})
        html = self.client.get("/").text

        self.assertEqual(problem, _problem(html))
        self.assertIn("Correct!", html)

        self.client.post("/next")
        html = self.client.get("/").text

        self.assertNotEqual(problem, _problem(html))
        self.assertEqual([], _messages(html))

    # -- help, one step at a time -----------------------------------------

    def test_help_adds_the_hint_then_each_step_in_order(self) -> None:
        page = self.client.get("/")
        steps = _steps_of(_problem(page.text))

        self.client.post("/help")
        html = self.client.get("/").text

        self.assertEqual(1, len(_shown_steps(html)))
        self.assertIn("Hint:", _shown_steps(html)[0])

        self.client.post("/help")
        html = self.client.get("/").text

        self.assertEqual(2, len(_shown_steps(html)))
        self.assertIn(steps[0], _shown_steps(html)[1])

        self.client.post("/help")
        html = self.client.get("/").text

        self.assertEqual(3, len(_shown_steps(html)))
        self.assertIn(steps[-1], _shown_steps(html)[-1])

    def test_every_revealed_step_stays_visible(self) -> None:
        page = self.client.get("/")
        for _ in range(4):
            self.client.post("/help")

        html = self.client.get("/").text

        self.assertEqual(4, len(_shown_steps(html)))

    def test_help_after_the_full_solution_says_so(self) -> None:
        page = self.client.get("/")
        for _ in range(4):
            self.client.post("/help")

        self.client.post("/help")
        html = self.client.get("/").text

        self.assertIn("The full solution is already shown.", _messages(html))

    def test_try_a_similar_one_loads_a_new_problem(self) -> None:
        page = self.client.get("/")
        for _ in range(4):
            self.client.post("/help")

        self.client.post("/next")
        html = self.client.get("/").text

        self.assertNotEqual(_problem(page.text), _problem(html))
        self.assertEqual([], _shown_steps(html))
        self.assertEqual([], _messages(html))

    # -- redirects ---------------------------------------------------------

    def test_every_post_redirects_to_the_page_with_303(self) -> None:
        page = self.client.get("/")
        answer, wrong = self.answer_of(page.text), self.wrong_answer_of(page.text)

        for action, data in [("/answer", {"reply": wrong}), ("/answer", {"reply": answer}), ("/help", {}), ("/next", {})]:
            with self.subTest(action):
                response = self.client.post(action, data=data)
                self.assertEqual(303, response.status_code)
                self.assertEqual("http://test/", response.headers["location"])

    def test_refreshing_after_a_post_does_not_submit_again(self) -> None:
        page = self.client.get("/")
        answer = self.answer_of(page.text)

        self.client.post("/answer", data={"reply": answer})
        html = self.client.get("/").text

        self.assertEqual(1, len(_messages(html)))
        self.assertNotIn('action="/answer"', html)

    # -- levels ------------------------------------------------------------

    def test_a_level_link_gives_that_level(self) -> None:
        html = self.client.get("/", params={"level": 3}).text

        self.assertEqual(3, len(solve(_problem(html))))


if __name__ == "__main__":
    unittest.main()
