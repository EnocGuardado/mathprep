"""The mathprep web page."""

import secrets

from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from markdown import markdown as to_html

from .linear import LEVELS, new_problem
from .practice import Practice

app = TestApp(app)
templates = Jinja2Templates(directory="templates")

_LESSON = to_html(
    (__import__("pathlib").Path(__file__).parent.parent / "lessons" / "algebra-1" / "linear-equations.md").read_text(encoding="utf-8"),
    extensions=["tables"],
)

_users: dict[str, Practice] = {}


def _key(request: Request) -> str:
    token = request.cookies.get("mathprep")
    if token is None or token not in _users:
        token = secrets.token_hex(16)
        _users[token] = Practice(new_problem(1, __import__("random").Random()))
    return token


def _page(request: Request, key: str, **extra) -> object:
    practice = _users[key]
    response = templates.TemplateResponse(
        request,
        "index.html",
        {
            "title": "mathprep",
            "levels": LEVELS,
            "level": 1,
            "lesson": _LESSON,
            "problem": str(practice.problem),
            "finished": practice.solution_shown,
            **extra,
        },
    )
    response.set_cookie("mathprep", key)
    return response


@app.get("/")
def page(request: Request):
    return _page(request, _key(request))


@app.post("/answer")
def answer(request: Request, reply: str = Form("")):
    key = _key(request)
    practice = _users[key]
    message = ""
    try:
        correct = practice.is_correct(reply)
    except ValueError as error:
        correct, message = False, str(error)
    if correct:
        message = "Correct!"
    elif not message:
        message = f"Not yet. {practice.next_help()}"
    return RedirectResponse("/", status_code=303, headers={"x-answer": "1"}).set_cookie and _page(request, key, message=message)


@app.post("/help")
def help_(request: Request):
    key = _key(request)
    return RedirectResponse("/", status_code=303).set_cookie and _page(request, key, message=_users[key].next_help())


@app.post("/next")
def next_problem(request: Request):
    key = _key(request)
    return RedirectResponse("/", status_code=303).set_cookie and _page(request, key)
