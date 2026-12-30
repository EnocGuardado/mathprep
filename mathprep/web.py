"""The mathprep web page."""

import random
import secrets
from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from markdown import markdown as to_html

from . import progress
from .practice import Practice
from .units import UNITS

_ROOT = Path(__file__).parent.parent
app = FastAPI()
templates = Jinja2Templates(directory=str(_ROOT / "templates"))

# Load the lesson of every unit into a dict by slug, instead of a single LESSON.
_UNITS_LESSONS: dict[str, str] = {}
for unit in UNITS:
    _UNITS_LESSONS[unit.slug] = to_html(
        (_ROOT / "lessons" / "algebra-1" / f"{unit.slug}.md").read_text(encoding="utf-8"),
        extensions=["tables"],
    )

# The default unit is the first one; keep a reference for the template.
DEFAULT_UNIT = UNITS[0]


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
            "unit": DEFAULT_UNIT.slug,
            "level": 1,
            "practice": Practice(DEFAULT_UNIT.new_problem(1, random.Random())),
            "history": [],
            "answered": False,
            "unaided": True,
            "counted": False,
        }
    return token, _users[token]


def _new_problem(state: dict, unit: "Unit", level: int) -> None:
    state["level"] = level
    state["practice"] = Practice(unit.new_problem(level, random.Random()))
    state["history"] = []
    state["answered"] = False
    state["unaided"] = True
    state["counted"] = False


def _finish(state: dict, solved_without_help: bool) -> None:
    """Record the problem once, whether the page is visited again or not."""
    if not solved_without_help:
        state["unaided"] = False
    if not state["counted"]:
        progress.save(state["unit"], state["level"], state["unaided"])
        state["counted"] = True


def _redirect(token: str) -> RedirectResponse:
    response = RedirectResponse("/", status_code=303)
    response.set_cookie("mathprep", token, httponly=True, samesite="lax")
    return response


def _page(request: Request, token: str, state: dict, unit: "Unit"):
    practice = state["practice"]
    response = templates.TemplateResponse(
        request,
        "index.html",
        {
            "title": "mathprep",
            "units": UNITS,
            "unit": state["unit"],
            "answer_label": unit.answer_label,
            "levels": unit.levels,
            "level": state["level"],
            "lesson": _UNITS_LESSONS[state["unit"]],
            "problem": str(practice.problem),
            "finished": practice.solution_shown,
            "answered": state["answered"],
            "messages": state["history"],
            "scores": progress.score(state["unit"]),
        },
    )
    response.set_cookie("mathprep", token, httponly=True, samesite="lax")
    return response


@app.get("/")
def page(request: Request):
    token, state = _state(request)
    # Figure out which unit the user wants.
    wanted_unit_slug = request.query_params.get("unit")
    chosen_unit = None
    if wanted_unit_slug is not None:
        # Find the unit with that slug.
        for u in UNITS:
            if u.slug == wanted_unit_slug:
                chosen_unit = u
                break
    # If no known unit was chosen, use the default.
    if chosen_unit is None:
        chosen_unit = DEFAULT_UNIT

    # If the chosen unit is different from the stored one, reset to level 1.
    if state["unit"] != chosen_unit.slug:
        state["unit"] = chosen_unit.slug
        state["level"] = 1
        _new_problem(state, chosen_unit, 1)
    elif request.query_params.get("level") is not None:
        # ?level= was given and stays in the current unit.
        try:
            level = int(request.query_params["level"])
        except ValueError:
            level = state["level"]
        if level in chosen_unit.levels and level != state["level"]:
            _new_problem(state, chosen_unit, level)
    else:
        # No level param: keep the current level.
        pass

    return _page(request, token, state, chosen_unit)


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


def _unit_from_slug(slug: str) -> "Unit":
    for u in UNITS:
        if u.slug == slug:
            return u
    return DEFAULT_UNIT


@app.post("/next")
def next_problem(request: Request) -> RedirectResponse:
    token, state = _state(request)
    unit = _unit_from_slug(state["unit"])
    _new_problem(state, unit, state["level"])
    return _redirect(token)
