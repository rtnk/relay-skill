# Interrupting and resuming

The state is in the files: statuses in the plan, „Przebieg” of the steps, `run.md`. A repeated `/relay-run` starts from "Start gate", with these differences:

- Instead of asking about the scope, commits and pauses, show the settings from `run.md` and ask whether they still apply. After `Stan przebiegu: zakończony`, ask about the scope anew, because the previous one is done. Do not ask again about files from its accepted list. With `Stan przebiegu: trwa`, also make sure that the run is not active in another session.
- If the last closed step has no row in `run.md` or its „Commit” column is empty, complete its check and commit before the loop.
- If a step is `[~]` and its last return `PYTANIE` or `BLOKADA` is unresolved, also after the user stopped the run, go back to that gate without starting the runner; the question is in „Przebieg” of the step. Otherwise resume the step with „wznowienie po przerwaniu”; if its last return was `kontrola: …` or a `BLOKADA` caused by tests, on the stronger model (section 2, point 2).
- If a `P*` or `R` entry is `[~]`, section 3 completes the round.
