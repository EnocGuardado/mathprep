"""The mathprep web page."""

import random
import secrets
from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from markdown import markdown as to_html

from .linear import LEVELS, new_problem
from .practice import Practice

app = FastAPI()
templates = Jinja2Templates(directory="templates")

LESSON = to_html(
    (Path(__file__).parent.parent / "lessons" / "algebra-1" / "linear-equations.md").read_text(encoding="utf-8"),
    extensions=["tables"],
)

_users: dict[str, Practice] = {}


def _key(request: Request) -> str:
    token = request.cookies.get("mathprep")
    if token is None or token not in _users:
        token = secrets.token_hex(16)
        _users[token] = Practice(new_problem(1, random.Random()))
    return token


def _response(request: Request, key: str, **extra) -> RedirectResponse:
    practice = _users[key]
    response = RedirectResponse("/", status_code=303)
    templates.TemplateResponse(
        request,
        "index.html",
        {
            "title": "mathprep",
            "levels": LEVELS,
            "level": 1,
            "lesson": LESSON,
            "problem": str(practice.problem),
            "finished": practice.solution_shown,
            **extra,
        },
    )
    response.set_cookie("mathprep", key)
    return response
