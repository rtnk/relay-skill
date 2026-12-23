# Files

| Path in `docs/plans/<slug>/` | Role | Written by |
|---|---|---|
| `<slug>.md` | plan; the summary is at the end | `relay-plan`, then every step and review |
| `<slug>.STEP{N}.md` | handoff of step N and its „Przebieg” | STEP1: `relay-plan`; later ones: the previous step; „Przebieg”: step N |
| `artifacts/` | logs, measurements, screenshots: baseline ones without a suffix, those from step N with `_step{N}` | every step |
| `artifacts/baseline.md` | baseline of the build and tests | `relay-plan`, or step 1 when not established; after the base moves: a step, a review or `relay-run` |
| `artifacts/tests/` | logs and results from `relay-tests.sh`; local only (`.gitignore` in the directory) | the script |
| `artifacts/run.md` | the orchestrator's log, `Stan przebiegu:` | `relay-run` |
| `artifacts/scenarios_r{K}/` | scenario evidence from round K: text is committed, screenshots stay local (`.gitignore` in the directory) | `relay-verifier` |
| `review/plan_check.md` | check of the plan before the start | `relay-plan`, `relay-review` |
| `review/review_r{K}.md` | report of round K; for a split review, a summary of the parts `review_r{K}_A.md`, `_B.md`… | `relay-review` |
| `review/scenarios_r{K}.md` | scenario results from round K and instructions for the user | `relay-verifier`; results from the user, results copied from round J and `→ D<n>`: `relay-review` |

- `docs/plans/` is the default; repository conventions may name another directory. `<slug>` is kebab-case, area and goal, for example `orders-sync-retry`.
- Links between plan files are relative; to another plan: `../<inny-slug>/<inny-slug>.md`.
