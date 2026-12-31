# mathprep

A personal math tutor: short lessons, then practice with step-by-step review. Algebra 1, Algebra 2, Trigonometry, Precalculus and Calculus.

**Status:** one unit works in a terminal (linear equations) and four units work on a web page with saved progress: linear equations, linear inequalities, systems of equations, and quadratics by factoring. The AI tutor and review scheduling come next.

## Try it

Needs Python 3.11 or later and nothing else.

```bash
python3 -m mathprep 1   # one step
python3 -m mathprep 2   # two steps
python3 -m mathprep 3   # x on both sides
```

Run the tests with `python3 -m unittest discover -t . -s tests`.

Run the web page with:

```bash
pip install -r requirements.txt
uvicorn mathprep.web:app
```

Progress is saved in SQLite. `MATHPREP_DB` sets where the database is; without it the file is `mathprep.db` in the current folder. The page shows, for each level, how many problems you finished and how many you solved without help.

Or run it in a container, as the homelab does:

```bash
docker build -t mathprep . && ./smoke-test.sh mathprep
docker run --rm -p 8080:8080 mathprep
```

## How it works

1. **Lesson:** a short explanation with worked examples.
2. **Practice:** problems generated in code, so there are always new ones.
3. **Review:** after a wrong answer, get a hint, then the next step, then the full solution. Ask the tutor questions at any point.
4. **Progress:** missed skills come back later for review.

## The main rule: code does the math, AI does the talking

| Job | Done by |
|---|---|
| Create problems and their answers | Code |
| Check your answer, including equivalent forms such as `2(x+1)` and `2x+2` | Code (SymPy) |
| Produce the solution steps | Code |
| Explain a step another way, answer questions | AI tutor through FreeLLMAPI |
| Draft lesson text | AI, reviewed by a person before merging |

The tutor receives the verified solution with each question. If FreeLLMAPI is unavailable, lessons, practice and grading still work.

## Design

- One Python web app (FastAPI) with server-rendered pages and KaTeX for math.
- SQLite for progress. One user, no accounts, home network only.
- Lessons are Markdown files in this repository, one folder per unit.
- Deployed to the homelab by Argo CD from the `argocd` repository.

## Roadmap

1. **First unit, complete:** Algebra 1, solving linear equations. Lesson, practice, review and saved progress.
2. AI tutor chat inside a problem.
3. Deploy to the homelab.
4. More units, in the order below.
5. Graphing problems and spaced review.

## Which units come first

The app supports review for a college math placement test, the ACCUPLACER Advanced Algebra and Functions test. When choosing a unit, its scope or its difficulty, favor what that test covers:

1. Linear equations and inequalities, systems of equations
2. Factoring and quadratics
3. Functions
4. Polynomial, rational and radical equations
5. Exponents and logarithms
6. Geometry and trigonometry

Calculus is not on the test, so it comes last. Generate original problems; never copy published test questions.
