"""Practice in a terminal."""

import random
from collections.abc import Callable
from pathlib import Path

from .linear import LEVELS, new_problem
from .practice import Practice

LESSON = Path(__file__).parent.parent / "lessons" / "algebra-1" / "linear-equations.md"


def run(ask: Callable[[str], str], say: Callable[[str], None], level: int, rng: random.Random) -> None:
    say(f"Level {level}: {LEVELS[level]}. Type your answer, h for help, l for the lesson, q to quit.")
    finished = unaided = 0
    solution_was_shown = False
    while True:
        practice = Practice(new_problem(level, rng))
        helped = False
        if solution_was_shown:
            say("Try a similar one:")
            say(f"Problem {finished + 1}:  {practice.problem}")
        else:
            say(f"\nProblem {finished + 1}:  {practice.problem}")
        while not practice.solution_shown:
            reply = ask("x = ").strip()
            if reply.lower() == "q":
                say(f"\nSolved without help: {unaided} of {finished}")
                return
            if reply.lower() == "l":
                say(LESSON.read_text(encoding="utf-8"))
                continue
            if reply.lower() == "h":
                helped = True
                say(practice.next_help())
                continue
            try:
                correct = practice.is_correct(reply)
            except ValueError as error:
                say(str(error))
                continue
            if correct:
                say("Correct!")
                unaided += not helped
                break
            helped = True
            say(f"Not yet. {practice.next_help()}")
        solution_was_shown = practice.solution_shown
        finished += 1
