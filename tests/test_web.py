"""The web page: lesson, one problem, check, step-by-step help, next, progress."""

import os
import re
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from fastapi.testclient import TestClient

from mathprep import web
from mathprep.linear import Equation, solve
from mathprep.web import app

_MESSAGES = re.compile(r'<p class="message">(.*?)</p>')
_SCORES = re.compile(r'Level (\d+): [^<]*</a> \((\d+) finished, (\d+) without help\)')


class WebTest(unittest.TestCase):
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

    def problem(self) -> Equation:
        return self.state()["practice"].problem

    def messages(self) -> list[str]:
        """The feedback and revealed steps, as the page shows them."""
        return _MESSAGES.findall(self.client.get("/").text)

    def scores(self, html: str | None = None) -> dict[int, tuple[int, int]]:
        """The finished and unaided counts a page shows, per level."""
        html = self.client.get("/").text if html is None else html
        return {int(level): (int(finished), int(unaided)) for level, finished, unaided in _SCORES.findall(html)}

    def answer(self) -> str:
        """The answer to the current problem, computed by code."""
        return str(solve(self.problem())[-1].result.d)

    def wrong_answer(self) -> str:
        return str(Fraction(self.answer()) - 1)

    # -- lesson ------------------------------------------------------------

    def test_shows_the_lesson_with_its_table(self) -> None:
        html = self.client.get("/").text

        self.assertIn("<h1>Solving linear equations</h1>", html)
        self.assertIn("<table>", html)

    # -- one problem -------------------------------------------------------

    def test_shows_one_problem_with_check_and_help(self) -> None:
        html = self.client.get("/").text

        self.assertIn(str(self.problem()), html)
        self.assertEqual([], _MESSAGES.findall(html))
        self.assertIn('action="/answer"', html)
        self.assertIn('action="/help"', html)

    def test_reloading_keeps_the_same_problem(self) -> None:
        self.client.get("/")
        practice = self.state()["practice"]

        self.client.get("/")

        self.assertIs(practice, self.state()["practice"])

    # -- checking an answer ------------------------------------------------

    def test_correct_answer_says_so_and_offers_the_next_problem(self) -> None:
        self.client.get("/")
        practice = self.state()["practice"]

        response = self.client.post("/answer", data={"reply": self.answer()}, follow_redirects=False)

        self.assertEqual(303, response.status_code)
        self.assertEqual("/", response.headers["location"])
        html = self.client.get("/").text
        self.assertEqual(["Correct!"], _MESSAGES.findall(html))
        self.assertNotIn('action="/answer"', html)
        self.assertIn('action="/next"', html)
        self.assertIn("Next problem", html)
        self.assertIs(practice, self.state()["practice"])

    def test_wrong_answer_gets_a_hint_kept_for_the_next_visit(self) -> None:
        self.client.get("/")

        self.client.post("/answer", data={"reply": self.wrong_answer()}, follow_redirects=False)

        html = self.client.get("/").text
        messages = _MESSAGES.findall(html)
        self.assertEqual(1, len(messages))
        self.assertTrue(messages[0].startswith("Not yet. Hint: "))
        self.assertIn('action="/answer"', html)

    def test_unreadable_answer_is_reported_without_hinting(self) -> None:
        self.client.get("/")

        self.client.post("/answer", data={"reply": "two"}, follow_redirects=False)

        self.assertEqual(["Type a number, such as 4, -1.5 or 3/2."], self.messages())

    def test_the_finished_problem_stays_until_the_next_one_is_asked_for(self) -> None:
        self.client.get("/")
        practice, text = self.state()["practice"], str(self.problem())

        self.client.post("/answer", data={"reply": self.answer()}, follow_redirects=False)

        html = self.client.get("/").text
        self.assertIs(practice, self.state()["practice"])
        self.assertIn(text, html)
        self.assertIn("Correct!", html)

        self.client.post("/next", follow_redirects=False)

        self.assertIsNot(practice, self.state()["practice"])
        self.assertEqual([], self.messages())

    def test_after_a_correct_answer_check_and_help_change_nothing(self) -> None:
        self.client.get("/")
        self.client.post("/answer", data={"reply": self.answer()}, follow_redirects=False)
        history = list(self.state()["history"])

        self.client.post("/answer", data={"reply": self.wrong_answer()}, follow_redirects=False)
        self.client.post("/help", follow_redirects=False)

        self.assertEqual(history, self.state()["history"])

    # -- help, one step at a time -----------------------------------------

    def test_help_adds_the_hint_then_each_step_in_order(self) -> None:
        self.client.get("/", params={"level": 2})
        steps = solve(self.problem())

        self.client.post("/help", follow_redirects=False)
        self.assertEqual([f"Hint: {steps[0].instruction}"], self.messages())

        self.client.post("/help", follow_redirects=False)
        self.assertEqual(
            [f"Hint: {steps[0].instruction}", f"That gives {steps[0].result}. Next: {steps[1].instruction}"],
            self.messages(),
        )

        self.client.post("/help", follow_redirects=False)
        self.assertEqual(
            [
                f"Hint: {steps[0].instruction}",
                f"That gives {steps[0].result}. Next: {steps[1].instruction}",
                f"That gives {steps[-1].result}.",
            ],
            self.messages(),
        )

    def test_every_revealed_step_stays_visible(self) -> None:
        self.client.get("/", params={"level": 2})
        for _ in range(3):
            self.client.post("/help", follow_redirects=False)

        self.assertEqual(3, len(self.messages()))

    def test_help_after_the_full_solution_says_so(self) -> None:
        self.client.get("/", params={"level": 2})
        for _ in range(3):
            self.client.post("/help", follow_redirects=False)

        self.client.post("/help", follow_redirects=False)

        self.assertEqual("The full solution is already shown.", self.messages()[-1])

    def test_try_a_similar_one_loads_a_new_problem(self) -> None:
        self.client.get("/", params={"level": 2})
        for _ in range(3):
            self.client.post("/help", follow_redirects=False)
        practice = self.state()["practice"]

        self.client.post("/next", follow_redirects=False)

        self.assertIsNot(practice, self.state()["practice"])
        self.assertEqual([], self.messages())

    # -- redirects ---------------------------------------------------------

    def test_every_post_redirects_to_the_page_with_303(self) -> None:
        self.client.get("/")
        for action, data in [
            ("/answer", {"reply": self.wrong_answer()}),
            ("/answer", {"reply": self.answer()}),
            ("/help", {}),
            ("/next", {}),
        ]:
            with self.subTest(action):
                response = self.client.post(action, data=data, follow_redirects=False)
                self.assertEqual(303, response.status_code)
                self.assertEqual("/", response.headers["location"])

    def test_refreshing_after_a_post_does_not_submit_again(self) -> None:
        self.client.get("/")
        self.client.post("/answer", data={"reply": self.answer()}, follow_redirects=False)

        self.assertEqual(["Correct!"], self.messages())
        self.assertNotIn('action="/answer"', self.client.get("/").text)

    # -- saved progress ----------------------------------------------------

    def test_a_correct_first_answer_is_saved_as_finished_and_unaided(self) -> None:
        self.client.get("/", params={"level": 1})

        self.client.post("/answer", data={"reply": self.answer()}, follow_redirects=False)

        self.assertEqual({1: (1, 1)}, self.scores())
        self.assertEqual({1: web.progress.Score(1, 1)}, web.progress.score(web.UNIT.slug))

    def test_a_correct_answer_after_help_is_saved_as_aided(self) -> None:
        self.client.get("/", params={"level": 1})
        self.client.post("/answer", data={"reply": self.wrong_answer()}, follow_redirects=False)

        self.client.post("/answer", data={"reply": self.answer()}, follow_redirects=False)

        self.assertEqual({1: (1, 0)}, self.scores())

    def test_a_correct_answer_after_the_hint_is_saved_as_aided(self) -> None:
        self.client.get("/", params={"level": 1})
        self.client.post("/help", follow_redirects=False)

        self.client.post("/answer", data={"reply": self.answer()}, follow_redirects=False)

        self.assertEqual({1: (1, 0)}, self.scores())

    def test_two_wrong_answers_reach_the_solution_and_are_saved_as_finished_but_aided(self) -> None:
        self.client.get("/", params={"level": 1})
        self.client.post("/answer", data={"reply": self.wrong_answer()}, follow_redirects=False)

        self.client.post("/answer", data={"reply": self.wrong_answer()}, follow_redirects=False)

        html = self.client.get("/").text
        self.assertIn("Try a similar one", html)
        self.assertEqual({1: (1, 0)}, self.scores(html))

    def test_the_full_solution_is_saved_as_finished_but_aided(self) -> None:
        self.client.get("/", params={"level": 2})
        for _ in range(3):
            self.client.post("/help", follow_redirects=False)

        self.assertEqual({2: (1, 0)}, self.scores())

    def test_each_problem_is_counted_once_even_if_the_form_is_sent_again(self) -> None:
        self.client.get("/", params={"level": 1})
        self.client.post("/answer", data={"reply": self.answer()}, follow_redirects=False)
        self.assertEqual({1: (1, 1)}, self.scores())

        self.client.post("/answer", data={"reply": self.answer()}, follow_redirects=False)
        self.client.post("/help", follow_redirects=False)
        self.client.post("/answer", data={"reply": self.wrong_answer()}, follow_redirects=False)

        self.assertEqual({1: (1, 1)}, self.scores())

    def test_progress_survives_an_app_restart(self) -> None:
        self.client.get("/", params={"level": 1})
        self.client.post("/answer", data={"reply": self.answer()}, follow_redirects=False)

        self.client.cookies.clear()  # A new browser after the restart.
        web._users.clear()  # The restart: the server remembers nothing.

        self.assertEqual({1: (1, 1)}, self.scores())

    def test_progress_is_not_tied_to_the_browser(self) -> None:
        self.client.get("/", params={"level": 1})
        self.client.post("/answer", data={"reply": self.answer()}, follow_redirects=False)

        other = TestClient(app)  # Another device, without the cookie.

        self.assertEqual({1: (1, 1)}, self.scores(other.get("/").text))

    def test_a_problem_without_help_is_not_counted_as_finished(self) -> None:
        self.client.get("/", params={"level": 1})

        self.assertEqual({}, self.scores())

    # -- session and levels ------------------------------------------------

    def test_the_session_cookie_is_httponly_and_samesite_lax(self) -> None:
        set_cookie = self.client.get("/").headers["set-cookie"]

        self.assertIn("httponly", set_cookie.lower())
        self.assertIn("samesite=lax", set_cookie.lower())

    def test_a_level_link_gives_that_level(self) -> None:
        for level in (1, 2, 3):
            with self.subTest(level):
                self.client.get("/", params={"level": level})
                self.assertEqual(level, len(solve(self.problem())))

    # -- fenced code blocks -----------------------------------------------

    def test_fenced_code_blocks_are_rendered_as_pre_blocks(self) -> None:
        """The quadratics-by-factoring lesson has fenced code blocks that must render as <pre>."""
        html = self.client.get("/", params={"unit": "quadratics-by-factoring"}).text

        # The example in "How to factor" contains these lines inside a fenced code block.
        # They should appear inside a <pre> block, not jumbled into one line.
        self.assertIn("<pre>", html)
        self.assertIn("</pre>", html)
        # The first code block in the lesson shows the ac method example
        self.assertIn("2x^2 + 7x + 3 = 0", html)
        self.assertIn("a = 2, b = 7, c = 3", html)
        self.assertIn("a * c = 6", html)
        # Check they are in a pre block by looking for newlines (or <br>) inside <pre>
        # The markdown fenced code block should produce <pre><code> with preserved line breaks
        self.assertIn("<pre><code>", html)

    def test_fenced_code_block_lines_are_preserved(self) -> None:
        """The lines inside a fenced code block should not be jumbled into one line."""
        html = self.client.get("/", params={"unit": "quadratics-by-factoring"}).text

        # Find all <pre><code> blocks and check the one from the fenced code block in "How to factor"
        import re
        pre_code_blocks = re.findall(r'<pre><code>(.*?)</code></pre>', html, re.DOTALL)
        self.assertTrue(pre_code_blocks, "Should have at least one <pre><code> block")
        
        # The fenced code block in "How to factor" contains the ac method example
        # It should have these lines preserved (not jumbled)
        found_ac_example = False
        for block in pre_code_blocks:
            if "2x^2 + 7x + 3 = 0" in block and "a = 2, b = 7, c = 3" in block:
                found_ac_example = True
                # The lines should be on separate lines, not concatenated
                self.assertIn("2x^2 + 7x + 3 = 0", block)
                self.assertIn("a = 2, b = 7, c = 3", block)
                self.assertIn("a * c = 6", block)
                # These should be on different lines, not concatenated into one
                self.assertNotIn("2x^2 + 7x + 3 = 0a = 2, b = 7, c = 3", block)
                break
        
        if not found_ac_example:
            # Debug: print all pre/code blocks to see what's actually rendered
            print("DEBUG: All <pre><code> blocks found:")
            for i, block in enumerate(pre_code_blocks):
                print(f"Block {i}: {repr(block[:200])}")
            # Also check what <pre> blocks exist
            pre_blocks = re.findall(r'<pre>(.*?)</pre>', html, re.DOTALL)
            print("DEBUG: All <pre> blocks found:")
            for i, block in enumerate(pre_blocks):
                print(f"Pre block {i}: {repr(block[:200])}")
        
        self.assertTrue(found_ac_example, "Should find the fenced code block with the ac method example")


if __name__ == "__main__":
    unittest.main()
