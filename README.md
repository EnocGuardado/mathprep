# mathprep

A personal math tutor: short lessons, then practice with step-by-step review. **Only Algebra 1 units exist so far; Geometry, Algebra 2, Precalculus and Calculus are planned.**

**Status:** the web app runs in the homelab with five complete Algebra 1 units: linear equations, linear inequalities, systems of equations, quadratics by factoring, and functions. Each unit has a Markdown lesson and 3 levels of generated practice with exact solution steps. Progress (finished / unaided count per level) is saved in SQLite. The AI tutor and spaced review are not built yet.

## Try it

Needs Python 3.11 or later. The terminal version needs nothing else; the web page needs `requirements.txt`.

```bash
python3 -m mathprep 1   # one step
python3 -m mathprep 2   # two steps
python3 -m mathprep 3   # x on both sides
```

Run the tests with `python3 -m unittest discover -t . -s tests`. To lint with Ruff, install it with `pip install ruff==0.17.8` and run `ruff check`.

Run the web page:

```bash
pip install -r requirements.txt
uvicorn mathprep.web:app
```

Progress is saved in SQLite. `MATHPREP_DB` sets the database path; default is `mathprep.db` in the current folder. The page shows, for each level, how many problems you finished and how many you solved without help.

Or run in a container, as the homelab does:

```bash
docker build -t mathprep . && ./smoke-test.sh mathprep
docker run --rm -p 8080:8080 mathprep
```

## How it works

1. **Lesson:** a short Markdown explanation with worked examples.
2. **Practice:** problems generated in code, so there are always new ones.
3. **Review:** after a wrong answer, get a hint, then the next step, then the full solution.
4. **Progress:** finished and unaided counts are saved per unit and level. Spaced review is planned but not implemented.

## The main rule: code does the math, AI does the talking

| Job | Done by |
|---|---|
| Create problems and their answers | Code |
| Check your answer (exact rational arithmetic with `fractions.Fraction`; accepts numbers, fractions, decimals, inequalities, or coordinate pairs depending on the problem type) | Code |
| Produce the solution steps | Code |
| Explain a step another way, answer questions | **Planned:** AI tutor through FreeLLMAPI |
| Draft lesson text | AI, reviewed by a person before merging |

If the AI tutor is unavailable, lessons, practice and grading still work.

## Design

- One Python web app (FastAPI) with server-rendered pages. Math is rendered as plain text; KaTeX is not used.
- SQLite for progress. One user, no accounts, home network only.
- Lessons are Markdown files in this repository, one folder per unit.
- Deployed to the homelab by Argo CD from the `argocd` repository.

## Roadmap

### Done
- **Web app deployed to homelab** (Docker, Argo CD)
- **Five units complete** with lessons, generated practice, step-by-step review, and saved progress:
  1. Solving linear equations (3 levels)
  2. Solving linear inequalities (3 levels)
  3. Solving systems of equations (3 levels)
  4. Solving quadratics by factoring (3 levels)
  5. Functions (3 levels)
- Terminal practice for linear equations
- Unit and integration tests run on every PR
- Security scan and container build on every PR

### Next
1. **AI tutor chat** inside a problem (hints, alternative explanations, questions)
2. **Spaced review** of missed skills
3. **More units**, in the order below

### Which units come first

The app targets the ACCUPLACER Advanced Algebra and Functions placement test. Units are ordered by what that test covers:

1. **Functions (done)**
2. Polynomial, rational and radical equations
3. Exponents and logarithms
4. Geometry and trigonometry
5. Calculus (not on the test, comes last)

**For all units:** generate original problems; never copy published test questions.

## How this app is built

An AI agent, **math-coder**, writes the code and lessons in small pull requests from short prompts. **Claude** writes those prompts and reviews the results. Tests, a security scan and a container build run on every pull request. A person reviews and merges; the agent cannot merge or change the workflows. The agent's own code is in https://github.com/EnocGuardado/argocd, folder `agents`.
