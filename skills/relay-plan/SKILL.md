---
name: relay-plan
description: Plans a change that does not fit in one agent session - analyses the code and writes in docs/plans/{slug}/ the plan {slug}.md with the first handoff for a relay of fresh sessions that ends with an independent review. Light mode - plan, implementation and independent review of a risky change in one session. Also resumes interrupted planning, rewrites an existing plan and corrects a plan in progress. Triggers - "przygotuj plan z handoffami", "rozpisz na kroki dla kolejnych agentów", "zaplanuj to etapami", "zrób z tego relay", "dokończ planowanie X", "skoryguj plan X", "relay-plan". Do not use for small changes.
---

# relay-plan: plan and handoffs for a relay of fresh sessions

First load the skill `relay-contract`.

Choose the cheapest way that is enough; the final decision comes after the analysis of the code (point 7):

- **Without relay:** a small change with one goal and a result visible at once in the tests. Say so in one sentence and do what the user asks.
- **Light mode:** the change fits in one session, but it changes behaviour, has conditions to preserve, or the user wants a plan and an independent review. Follow the procedure with the differences from the section "Light mode".
- **Full mode:** the change does not fit in one session.

If the repository has its own complete process for new features (specification, tasks, implementation), use that instead of relay.

**Do not change production code** until the plan is `w toku`. Run an experiment needed for the analysis only locally and undo it right after checking.

## Procedure

1. **Check what already exists.** Run `ls docs/plans/`, then:
   - there is a plan of this change with `Status planu: szkic`: follow `references/resume.md` (in this skill's directory),
   - the user asks for a correction of a plan with another status: follow `references/correction.md` (same directory),
   - there is a plan without handoffs: rewrite it into the layout and sections of the template with `Status planu: szkic`, fill the gaps (including the header from point 2 and the baseline from point 4) and go to point 8 without repeating the full analysis,
   - there is another plan about this area: read its „Podsumowanie” and „Poza zakresem” and link it as „Poprzedni plan”; if it is `w toku`, ask whether to extend it with a correction.

2. **Establish the state of the repository.** Read the repository conventions. Determine the working and the target branch (`git symbolic-ref --short refs/remotes/origin/HEAD`; on an error `origin/main`, `main` or as the conventions say), `Bazowy SHA` = `git rev-parse --short HEAD`, and `git status --short -uall`. Record the user's answers from this point in „Decyzje” as soon as the plan exists.
   - If the current branch is the target, propose a new one as in `references/commit.md` of the contract (choose `<slug>` now). After consent, create it before you create the plan files.
   - If there are uncommitted changes, ask whether the plan is to cover them. If not, the user should commit or put them away before you determine `Bazowy SHA`. If so, name them in STEP1 (point 8) with the instruction that step 1 adds them to its `Pliki kroku:`.

3. **Establish the goal and create the plan.** List what is to change, what must stay the same (behaviour, public contracts, data format, compatibility, configuration…) and the constraints. Word the goals so that they can be checked.

   Create the files at once: `mkdir -p docs/plans/<slug>/artifacts docs/plans/<slug>/review` and `docs/plans/<slug>/<slug>.md` with the whole `references/plan-template.md` of the contract, the header filled in (`Status planu: szkic`) and the goals. Leave the fields `<…>` in sections that have no content yet: they tell a resumed session what is missing. From now on, record findings, questions and answers in the plan as you go.

4. **Measure the baseline.** Run the build, the tests and the linter (if the repository configures one) at `Bazowy SHA`. Write `artifacts/baseline.md` as described in "Baseline and completion criterion" of the contract, and the commands, pitfalls and the line `Stan wyjściowy:` in „Środowisko i pułapki”. Start a long run in the background and continue the analysis.
   - Uncommitted changes outside the plan directory: measure in a temporary `git worktree` at `Bazowy SHA` and remove it afterwards. If it does not build there, measure on the current tree and list these changes in `baseline.md`.
   - Red tests: list every failure by name. For a failure in the area of the change, ask in point 6 whether the plan covers the repair (a goal and a step) or it goes to „Poza zakresem”. A red test cannot be the method of verifying a goal unless a step of the plan repairs it.
   - The build fails: ask in point 6 whether to repair it as step 1, which then also adds the test results to `baseline.md` (recommended), or whether the user does it. In the second case the plan stays `szkic`; resume planning after the repair.
   - It cannot be run: write `Stan wyjściowy: nieustalony — {powód}, ustala krok 1` without a link to `baseline.md`. Step 1 establishes the baseline before its first change, writes the file and adds the link.
   - **An application** that can be run: start it once, perform one action in it and write the line `Aplikacja:` in „Środowisko i pułapki”. A fresh session must be able to start, operate and clean up from it without asking, always on its own instance: a port chosen from the free ones, a temporary database and directories. If the repository already has such a description (README, Makefile, a project skill), link to it instead of copying. For a secret, give the name of the variable and where to get it, never the value. If the application does not start or access is missing, ask in point 6 which it is to be: the user gives access, a step prepares the environment, or the user performs the scenarios. If the application will only be created in the plan, write `ustala krok N`, also in the handoff of that step. If there is nothing to run, write `brak — {powód}`.
   - If running changed the tree (compare `git status --short -uall` from before and after), delete the new files, but restore tracked ones only if they had no uncommitted changes before. Describe this in „Środowisko i pułapki”.

5. **Analyse the code, do not guess.** If there is more than one area, start with the line `Do rozpoznania: …` with the list of areas in „Jak to działa teraz”. After each area, add the findings to „Jak to działa teraz” and „Problemy” and remove it from the list; delete the line when it is empty. In each area check:
   - the files affected and the call paths (LSP `findReferences`, `incomingCalls`; without LSP, text search),
   - tests, configuration, dependency registrations, build scripts,
   - places that refer to something by name or text (reflection, serialization, configuration keys, templates, scripts),
   - the history of the key files (`git log --oneline -- <plik>`).

   Look for real costs and risks, discrepancies (two places that describe the same thing differently) and hidden dependencies. Every claim in the plan has an anchor or the remark „do potwierdzenia w kroku N”.

   For a large codebase you may give the exploration to read-only subagents (such as `Explore`), one area each, with anchors in the result. Check the claims on which the plan rests in the code yourself.

6. **Gate: questions.** Write the questions in „Otwarte pytania” (`Q1`, `Q2`…), each with an assumption that holds until the answer. Ask now and wait for the answer when the question decides about the scope, about step 1 or, in later steps, about behaviour, a contract or existing tests, and the answer does not need the result of an earlier step. Record the answers as described in "Decisions and questions" of the contract.

7. **Complete the plan:**
   - The diagnosis comes before the solution: „Jak to działa teraz”, and „Problemy” with specifics.
   - Every significant alternative gets an entry in „Decyzje” with a one-sentence reason and the rejected option.
   - „Weryfikacja” says how each goal will be checked. Values come from a measurement (with its conditions) or from a calculation that is shown. If a starting value is missing, the first step establishes it.
   - „Co musi zostać zachowane” has a method of checking for each item.
   - „Scenariusze” cover each goal visible from the outside and each condition to preserve that no test guards; the table then has only `S<n>`. Describe whole behaviour, not the variants that tests check: usually 1–3 scenarios, at most about 8, with specific accounts, data and an unambiguous result; the performer follows `references/scenarios.md` of the contract. Perform a scenario of a condition to preserve right away, to learn its starting state. For a library with a changed public API, use a small script that calls it. If there is nothing to run, write `(brak) — {powód}`.
   - „Środowisko i pułapki” has the build and test commands and known pitfalls with workarounds.
   - „Poza zakresem” says what is deliberately left out and why.
   - „Kolejność prac”: a step comes after those it depends on; within these limits, first the steps that remove uncertainty (exploration, a missing baseline), then in order of growing risk. Each step has one checkable result, meets the completion criterion by itself and fits in one session.
   - Intermediate reviews `P*`, when there are more than 5 implementation steps: after a risky step and after a stage, roughly every 3–4 steps, not right before `R`. The entry gives the range of steps and the goals that can be checked after them, and scenarios only when later steps rely on them. The last entry is `R`.

   **Dividing into steps.** Use as few steps as possible, because each one means reading the plan and the code again, a new handoff and a separate verification. Only these justify a separate step:
   - a result that shapes the further work (exploration, measurement, prototype),
   - a part that must be checked or reverted separately (data migration, public contract, switching to a new path),
   - size: the whole does not fit in one session, roughly more than 30 changed files, or more for a uniform, mechanical change.

   A division by layers, by modules or into "code, then tests" is not a reason. One step means `Tryb: lekki`, more mean `Tryb: pełny`.

   **`Notatki:`** Step 2 and later ones get no handoff now, so write in their entries what you learned in the analysis and later sessions will not know: anchors, values, pitfalls and conditions that concern only that step. Do not repeat other sections of the plan.

   With more than about 10 implementation steps, propose separate plans, one for each stage. Take the first one through the whole procedure. Leave the others as `szkic` plans with goals, findings from the analysis and the link „Poprzedni plan”; you complete them by resuming when the previous stage is closed.

   Save artifacts of the analysis (such as measurements) in `artifacts/` without a suffix.

8. **Write the handoff of step 1**, `<slug>.STEP1.md` in the plan directory, from `references/handoff-template.md` of the contract: complete, `Handoff: gotowy`, with „Stan repozytorium” and the footer. The handoff of every later step is written by the step before it, which knows the actual state of the code.

9. **Check the plan.**
   1. Run the "Consistency check" and fix the errors.
   2. Start the agent `relay-plan-reviewer`; the prompt contains only the path of the plan. Wait for the result and save it unchanged in `review/plan_check.md` (it replaces the previous one).
   3. Fix the gaps in the plan and the handoff, and add the line `Poprawione: K1, K2…` below the result in `plan_check.md`. If a gap needs the user's decision, ask.
   4. If any gaps were `blokujące`, start the agent a second and last time after the fixes. Show the user the `blokujące` ones that you still cannot remove, and ask; do not go on until there is an answer.

10. **Open the plan for implementation.** If the plan has scenarios, show them (number, behaviour, expected result, performer with the reason) together with the line `Aplikacja:` and ask for consent; after corrections, ask again. Record the consent in „Decyzje” (`scenariusze S1–S4 zatwierdzone`); without it the plan stays `szkic`. Then set `Status planu: w toku` and run the "Consistency check" once more. Outside the plan directory, `git status --short -uall` must look as in point 2.

11. **Finish with a summary for the user:** main findings, baseline, scenarios or the reason why there are none, order of the steps, decisions, the result of the plan check, open questions that need the user's decision, a proposed commit of the plan directory (`references/commit.md` of the contract) and the start commands to choose from:
    - step by step: `Nowa sesja: /relay-step docs/plans/<slug>/<slug>.STEP1.md`
    - everything from one session: `/relay-run docs/plans/<slug>/<slug>.md`

## Light mode

One session plans, implements and orders the review; the reviewer still starts with a fresh context. Differences in the procedure:

- **Point 7:** `Tryb: lekki`; „Kolejność prac” has step 1 and `R`, without `P*`.
- **Point 9:** only the "Consistency check". `relay-plan-reviewer` checks whether a session without extra knowledge can start the step, and here the same session starts it.
- **Points 10–11:** in one question, ask for consent to the scenarios and whether to implement at once in this session (recommended) or later.
  - At once: set the plan to `w toku`, load `relay-step` and carry out step 1 (skip its section 2, because the plan and the handoff are in your context), then `relay-review` for `R`. Ask about a commit once, at the end of the review.
  - Later: another session will start the plan, so do the whole point 9, then points 10 and 11.
