# Correcting a plan in progress

"Procedure" means the procedure of `relay-plan`. Other section names in quotation marks are sections of `relay-contract`.

The input is the plan and the reason: from the command, from „Decyzje”, from a question in „Przebieg” of a step, from `artifacts/run.md` or from `review/plan_check.md`. If the reason is unclear and there is no unfinished correction (point 1), ask one question.

- The plan is `w toku`: follow the points below.
- `gotowy do review`: the same; an added step brings back `w toku`.
- `w review`, and the report of the current round is saved: put the steps before this review entry, write `decyzje: D<n>` in the note of the round, set the entry back to `[ ]` and the plan to `w toku`. If there is no report, first complete the round in `relay-review`.
- `zakończony`: make a new plan with the link „Poprzedni plan”.

1. **Read** the plan, the notes and „Przebieg” of the steps the reason concerns, and the handoffs of open steps. „Decyzje” may already have a correction with a list of changed entries. If the plan or the handoffs do not reflect it yet, complete it from point 4; if they do, but it still has `korekta: trwa`, continue from point 5. The choice of „korekta planu” without such a list is only a reason.
2. **Check the state** as described in "Repository state", against the last `gotowy` handoff and its „Przebieg”. On drift, ask before you write the new state in a handoff.
3. **Analyse only the affected area** (rules from point 5 of the procedure) and present a proposal: what changes in goals, conditions, scenarios, scope and steps (added, changed, cancelled, order), why, what the alternative is, and whether the partial changes of a `[~]` step are to be kept or reverted (show the list of files). Before you change other files, record the user's decision in „Decyzje” with the list of entries to change and the marker `korekta: trwa`; a decision that it replaces stays, with `→ D<n>` added. Make corrections that need no decision under "Decisions and questions" (such as anchors and descriptions from `review/plan_check.md`) without asking.
4. **Make the changes.**
   - Do not touch closed steps, their notes and handoffs; a new step corrects their result.
   - A new step gets a number or a letter as in "Order of work" and `Notatki:` in its entry; divide sparingly, as in "Dividing into steps" of the procedure. If the mode is `Tryb: lekki` and there is more than one open step, change it to `pełny`. To change the order, move the entries; the numbers stay. Cancel a step as in `references/skip-step.md` of the contract; its handoff file, if there is one, stays.
   - If a `[~]` step stays, correct its handoff except for „Stan repozytorium”, and add to its „Przebieg” (above the footer) `korekta planu: D<n>` and what happens to the partial changes. If another step is to come before it, set it back to `[ ]`.
   - Write a revert of partial changes, with the confirmed list of files, as the first item of „Kroki” in the nearest open step (if there is none, add a step), with the rule „Wycofanie zmian” from the contract. The correction itself does not change code.
   - Adjust the plan sections the decision concerns, the column „Krok” in „Problemy”, open questions, scenarios, and the scope and goals of open `P*`. A removed scenario disappears from the plan and its number stays in the decision; a new one gets the next number; if scenarios change and the plan has no line `Aplikacja:`, do point 4 of the procedure. Cancel a `P*` with no steps left after it. `Bazowy SHA` and the baseline stay.
   - The handoff of the nearest open step gets all sections, the current „Stan repozytorium” (except for a `[~]` step) and `gotowy`. For later steps, correct `Notatki:`; if one of them already has a handoff, set it to `szkic` and write what changed in it in `Notatki:`.
   - If no implementation steps are open any more, set `Status planu: gotowy do review`.
5. **Check the plan** as in point 9 of the procedure; this check does not change the plan status. If no implementation steps are open, the "Consistency check" is enough.
6. **Finish.** Do this also when the user gives up the correction, but then first add steps, as in point 4, for the findings „poprawić teraz” from the last review. Remove the markers `korekta: trwa` from „Decyzje”. Then give: what changed, the decisions, the result of the check, a proposed commit of the plan directory, and the start command:
   - `/relay-run docs/plans/<slug>/<slug>.md` if `artifacts/run.md` has an interrupted run,
   - otherwise `Nowa sesja: /relay-step docs/plans/<slug>/<slug>.STEP{N}.md`, or `/relay-review docs/plans/<slug>/<slug>.md` when the next entry is `P*` or `R`.
