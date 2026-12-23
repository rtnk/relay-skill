# Fixes and the next round

Section numbers refer to `relay-review`.

## Fix steps

1. Group the findings into as few steps as possible, each small enough for one session. The scope of a step is the IDs of its findings. Number and place follow "Order of work" of the contract: before `P*`, the first free letter after the last step (`3b`); before `R`, the next number.
2. Write the handoff of the first one from the template, `gotowy`. For the others, `Notatki:` in the entry with the same range of knowledge is enough:
   - „Stan repozytorium” is the current state; „Stan po kroku K” describes the last closed step, from its „Przebieg”, with a link to the report,
   - „Pliki i symbole” has the anchors from the report; mark a missing one „do potwierdzenia w kroku {N}”,
   - „Weryfikacja” has, for every ID, a check that shows that the finding is gone, and the methods from the plan for the affected goals and conditions.
3. Then in one write of the plan: the entries of the steps directly before the review entry, the review entry back to `[ ]` (the notes of the rounds stay), `Status planu: w toku`.

   ```markdown
   3b. [ ] **Poprawki po review pośrednim.** Zakres: R1-1, R1-2. Handoff: [`STEP3b`](<slug>.STEP3b.md)

   P1. [ ] **Review pośredni po kroku 3.** Zakres: kroki 1–3; cele: 1, 2.
      Runda 1: [raport](review/review_r1.md), drzewo: 3f2a9c1…, werdykt: WYMAGA POPRAWEK, decyzje: D4–D5
   ```

Do not change the handoff of the next implementation step after `P*`, except for adding the findings deferred to it; the last fix step updates it while closing.

## Scenarios in the next round

Divide the agent's scenarios that this entry covers:

- **affected:** without the result `działa` in the previous round, or connected with a fixed finding, or with a goal or condition that `Pliki kroku:` of the fixes may have influenced. When in doubt, treat a scenario as affected,
- **remaining,**
- **settled:** the result has `→ D<n>`; do not order these.

| Situation | What to order from `relay-verifier` |
|---|---|
| `Pliki kroku:` of the fixes are only tests and documentation | nothing |
| `P*` | the affected ones; if there are none, nothing |
| `R` | `Scenariusze: <dotknięte>; potem: <pozostałe>`; if none are affected, all remaining ones in `Scenariusze:` |

The agent goes through the scenarios after `potem:` only when all affected ones work, because after a failure there will be another round anyway. Copy the rows that were not ordered or were left out from the previous report as described in `references/scenarios.md` of `relay-contract`.
