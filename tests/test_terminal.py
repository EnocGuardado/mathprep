import random
import unittest

from mathprep.linear import new_problem, solve
from mathprep.terminal import run


def play(*replies):
    """Run a session with these replies, then quit. Returns everything printed."""
    remaining = iter([*replies, "q"])
    printed = []
    run(ask=lambda prompt: next(remaining), say=printed.append, level=2, rng=random.Random(1))
    return "\n".join(printed)


class TerminalTest(unittest.TestCase):
    def setUp(self):
        problem = new_problem(2, random.Random(1))
        self.steps = solve(problem)
        self.answer = str(self.steps[-1].result.d)

    def test_correct_answer_counts_and_moves_on(self):
        output = play(self.answer)

        self.assertIn("Correct!", output)
        self.assertIn("Solved without help: 1 of 1", output)

    def test_wrong_answer_gives_a_hint_and_another_try(self):
        output = play("99", self.answer)

        self.assertIn(f"Not yet. Hint: {self.steps[0].instruction}", output)
        self.assertIn("Correct!", output)
        self.assertIn("Solved without help: 0 of 1", output)

    def test_unreadable_answer_is_not_counted_as_wrong(self):
        output = play("four", self.answer)

        self.assertIn("Type a number", output)
        self.assertIn("Solved without help: 1 of 1", output)

    def test_moves_on_after_showing_the_full_solution(self):
        output = play("h", "h", "h")

        self.assertIn(f"That gives {self.steps[-1].result}.", output)
        self.assertIn("Problem 2", output)
        self.assertIn("Solved without help: 0 of 1", output)

    def test_offers_a_similar_problem_after_the_full_solution(self):
        output = play("h", "h", "h")

        self.assertIn("Try a similar one:\nProblem 2", output)

    def test_shows_the_lesson(self):
        self.assertIn("# Solving linear equations", play("l"))


if __name__ == "__main__":
    unittest.main()
