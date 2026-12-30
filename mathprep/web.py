"""The mathprep web page."""

import random
import secrets
from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from markdown import markdown as to_html

from . import progress
from .linear import new_problem
from .practice import Practice
from .units import UNITS

UNIT = UNITS[0]
_ROOT = Path(__file__).parent.parent
app = FastAPI()
templates = Jinja2Templates(directory=str(_ROOT / "templates"))

LESSON = to_html(
    (_ROOT / "lessons" / "algebra-1" / f"{UNIT.slug}.md").read_text(encoding="utf-8"),
    extensions=["tables"],
)

# One session per browser cookie: the current problem, its revealed help and the
# feedback given so far. Everything lives here, so a POST can redirect to /
# and the page the redirect shows is never empty. Finished problems are counted
# in the database, so progress does not depend on this cookie or this process.
_users: dict[str, dict] = {}


def _state(request: Request) -> tuple[str, dict]:
    token = request.cookies.get("mathprep")
    if token is None or token not in _users:
        token = secrets.token_hex(16)
        _users[token] = {
            "level": 1,
            "practice": Practice(new_problem(1, random.Random())),
            "history": [],
            "answered": False,
            "unaided": True,
            "counted": False,
        }
    return token, _users[token]


def _new_problem(state: dict, level: int) -> None:
    state["level"] = level
    state["practice"] = Practice(new_problem(level, random.Random()))
    state["history"] = []
    state["answered"] = False
    state["unaided"] = True
    state["counted"] = False


def _finish(state: dict, solved_without_help: bool) -> None:
    """Record the problem once, whether the page is visited again or not."""
    if not solved_without_help:
        state["unaided"] = False
    if not state["counted"]:
        progress.save(UNIT.slug, state["level"], state["unaided"])
        state["counted"] = True


def _redirect(token: str) -> RedirectResponse:
    response = RedirectResponse("/", status_code=303)
    response.set_cookie("mathprep", token, httponly=True, samesite="lax")
    return response


def _page(request: Request, token: str, state: dict):
    practice = state["practice"]
    response = templates.TemplateResponse(
        request,
        "index.html",
        {
            "title": "mathprep",
            "levels": UNIT.levh,
            "level": state["level"],
            "lesson": LESSON,
            "problem": str(practice.problem),
            "finished": practice.solution_shown,
            "answered": state["answered"],
            "messages": state["history"],
            "scores": progress.score(UNIT.slug),
        },
    )
    response.set_cookie("mathprep", token, httponly=True, samesite="lax")
    return response


@app.get("/")
def page(request: Request):
    token, state = _state(request)
    wanted = request.query_params.get("level")
    if wanted is not None:
        try:
            level = int(wanted)
        except ValueError:
            level = state["level"]
        if level in UNIT.levh and level != state["level"]:
            _new_problem(state, level)
    return _page(request, token, state)


@app.post("/answer")
def answer(request: Request, reply: str = Form("")) -> RedirectResponse:
    token, state = _state(request)
    if not state["answered"]:
        practice = state["practice"]
        if practice.solution_shown:
            state["history"].append("The full solution is already shown.")
            _finish(state, False)
        else:
            try:
                correct = practice.is_correct(reply)
            except ValueError as error:
                state["history"].append(str(error))
            else:
                if correct:
                    state["answered"] = True
                    state["history"].append("Correct!")
                    _finish(state, True)
                else:
                    state["unaided"] = False
                    state["history"].append(f"Not yet. {practice.next_help()}")
                    if practice.solution_shown:
                        _finish(state, False)
    return _redirect(token)


@app.post("/help")
def help_(request: Request) -> RedirectResponse:
    token, state = _state(request)
    if not state["answered"]:
        practice = state["practice"]
        if practice.solution_shown:
            state["history"].append("The full solution is already shown.")
        else:
            state["unaided"] = False
            state["history"].append(practice.next_help())
            if practice.solution_shown:
                _finish(state, False)
    return _redirect(token)


@app.post("/next")
def next_problem(request: Request) -> RedirectResponse:
    token, state = _state(request)
    _new_problem(state, state["level"])
    return _redirect(token)
