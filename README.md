# mathprep

A personal math tutor: short lessons, then practice with step-by-step review. Algebra 1, Algebra 2, Trigonometry, Precalculus and Calculus.

**Status:** planning. No app code yet.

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
4. The rest of Algebra 1, then Algebra 2, Trigonometry, Precalculus and Calculus.
5. Graphing problems and spaced review.
