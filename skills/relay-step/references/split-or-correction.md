# Splitting the step or correcting the plan

Section numbers refer to `relay-step`.

## The step is too big

1. Stop in a consistent state that meets the completion criterion.
2. Narrow the plan entry to the finished part and write in „Przebieg” what moves on.
3. Put the rest directly after it as a step with the next letter, numbered as in "Order of work" of the contract, with its own handoff (such as `<slug>.STEP3b.md`). Change `Tryb: lekki` to `pełny`.
4. Close the step by sections 5 and 6; the new step is the next one.

## The user chose „korekta planu”

1. Record it in „Decyzje” with `korekta: trwa`.
2. If the scope of the step is done, close it. Otherwise leave it `[~]` with the state of the work in „Przebieg”.
3. Propose a commit as in section 7. If the step stays `[~]`, commit only the plan directory and do not write `Pliki kroku:`.
4. Finish with `Nowa sesja: /relay-plan korekta docs/plans/<slug>/<slug>.md — <powód>`.
