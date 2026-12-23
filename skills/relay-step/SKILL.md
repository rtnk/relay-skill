---
name: relay-step
description: Carries out one step of a relay plan (docs/plans/{slug}/{slug}.STEP{N}.md) in a fresh session - checks that the handoff is current, does and verifies the step, updates the plan and writes the next handoff. Triggers - "zrealizuj STEP3", "zrealizuj krok N planu X", "kontynuuj plan X", "następny krok planu X", "kolejny krok relay", "relay-step", or a path docs/plans/*/*.STEP*.md.
---

# relay-step: carry out one step

First load the skill `relay-contract`.

## 1. Determine the step

Start with the plan header and „Kolejność prac”, also when you were given the path of a handoff.

- `Status planu: szkic`: stop and point to `relay-plan`. `zakończony`: say so and finish.
- **You were given the plan, its directory or „kontynuuj plan X”:** take the next entry (defined in the contract). If `artifacts/run.md` has `Stan przebiegu: trwa` or `przerwany`, first ask one question: resume `/relay-run`, or do only this entry.
- **You were given a step** (a path `<slug>.STEP{N}.md` or a number): carry it out if it is the next entry. If it is closed, do not repeat it; say so and propose the next entry. If an open entry stands before it, stop and propose starting with that one.
- The next entry is `P*` or `R`: hand over to the skill `relay-review`.
- The user wants to skip the step: follow `references/skip-step.md` of the contract, then give the start command for the next entry (section 7).
- Unclear: ask one question.

## 2. Read

Read the whole handoff and the whole plan, except „Jak to działa teraz”, „Problemy” and „Proponowane zmiany”, which you read only when the handoff names them. Read earlier handoffs only if needed. Load the skills named in the handoff.

## 3. Check that you can start

Do this in order, before you change anything in the code:

1. **Base SHA check** from the contract.
2. **Handoff.** If STEP1 is missing or `szkic`, stop and point to `relay-plan`. Follow `references/refresh-handoff.md` (in this skill's directory) instead of point 3 when:
   - the handoff of another step is missing or `szkic`, or
   - it is `gotowy` but outdated: between step K from its heading „Stan po kroku K” and this step there is a closed step with a `gotowy` handoff (for example `3b` was done and `3c` skipped, but the heading says „Stan po kroku 3”).
3. **Drift.** Compare „Stan repozytorium” in the handoff with the current state, and look up the anchors from „Pliki i symbole” in the code. On drift, ask, and record accepted differences in „Przebieg”.
4. **Resuming**, when the step is `[~]` or „Przebieg” already describes work. Establish with `git status --short -uall` and `git diff <HEAD z handoffu>` what from „Przebieg” is really in the code, and continue from the first thing not done. If „Przebieg” already has `Pliki kroku:`, the step was being closed: do not carry it out again. Do only what later entries require (a mismatch found by a check, a decision), then go through sections 5 and 6 from the beginning, correcting existing records instead of duplicating them and adding the missing ones.
5. **Open questions** of the plan that concern this step and have no `→ D…`: ask them in one set.

## 4. Do only the scope of the step

- Mark the step `[~]` in the plan and write `W toku <date +%F>.` after its title.
- If the line `Stan wyjściowy:` in the plan says „nieustalony”, do "Running the tests" from the contract before the first code change, write `artifacts/baseline.md` and correct that line, with a link to the file.
- Do not touch anything listed in „Poza zakresem” and do not refactor along the way.
- After every significant change, add to „Przebieg” (above the footer, never below it): what, where (anchor), deviation from the plan, problem and workaround. This is the step's memory; it survives context compaction and an interrupted session.
- **Gate.** Before you change behaviour, a public contract or existing tests, get the user's decision and record it in „Decyzje”.
- **Plan correction.** If the goals, limits, an existing decision or the set, order or goals of later steps must change, ask before you close the step, with „korekta planu” as one of the options.
- Record code added only for the time of the work (diagnostics, flags, stubs) in „Zmiany tymczasowe” of the plan.
- If the step is too big for one session, if „Decyzje” says to split it, or if the user chose „korekta planu”, follow `references/split-or-correction.md` (in this skill's directory).

## 5. Verify by running, not by declaring

While working, run only the tests affected by the change. At the end, after the last code change, do the full "Running the tests" from the contract (the check and the review use this result) and the checks from „Weryfikacja” of the handoff with the method from the plan. Compare the result with the baseline and the completion criterion in the contract. Save artifacts in `artifacts/` with the suffix `_step{N}`, and record the results, including failures, in „Przebieg”.

- Run the application only as your own instance, on a free port with temporary data. Before you send anything to it, confirm that the process listening on the port is yours. Do not use or stop anyone else's.
- If the criterion is not met, the step does not get `[x]`. If you cannot fix that within the step's scope, ask.
- If a check needs a human, but a scenario with the performer `użytkownik` covers it and further work does not depend on the result, do not wait; write `do sprawdzenia w S<n>` in „Przebieg” and in the note.
- For any other check that needs a human (a device, access, judgement), say what to do and what result to report, and wait.
- If something cannot be verified, say so and why.

## 6. Close the step

`[x]` is the last write of the step. Keep this order:

1. **This handoff.** Tick the completed items in „Weryfikacja”. In „Przebieg”, record the results and, in one line, `Pliki kroku:`. This is the file set since the HEAD from this handoff, without files that were changed earlier and that the step did not touch, plus files the step restored to their state at that HEAD (such as temporary code removed after the previous step was committed; only `git status --short -uall` shows them). List files that appeared without the step (build output, the user's changes) as `Pliki spoza kroku:`.
2. **Plan.** Update „Decyzje”, „Środowisko i pułapki”, „Zmiany tymczasowe”, „Otwarte pytania” (new ones too) and, after a deviation, „Proponowane zmiany”. In the entries and `Notatki:` of later steps, within their goals, correct the anchors, values and details this step changed and add findings they will need.
3. **Handoff of the next open implementation step**, also when a `P*` stands before it, with every section and `Handoff: gotowy`. Do not write handoffs for later steps.
   - No file: write it from `references/handoff-template.md` of the contract. Take „Stan po kroku N” from „Przebieg”, „Warunki konieczne” and the verification from the plan, files and values from `Notatki:`, checked in the code. In the plan, replace `Notatki:` with the handoff link.
   - `szkic`: fill in all sections the same way.
   - `gotowy`: replace „Stan repozytorium” and „Stan po kroku N” (with this step's number), and correct the anchors, values, conditions and steps affected by the changes.
4. **"Consistency check"** from the contract.
5. **In one write:** `[x]` with the note `Wykonany <date +%F>`, the handoff link, changes, deviations, corrected values, decisions and artifacts (`artifacts/*_step{N}.*`); if no implementation steps remain, also `Status planu: gotowy do review`. Then run the consistency check again: only now can it detect a missing `gotowy` handoff of the next step.

## 7. Finish

In `Tryb: lekki`, do not ask about a commit or give a start command: state the result in one sentence and go on in this session to the next entry, a fix step or the review (skill `relay-review`).

Otherwise tell the user briefly what was done, the verification results, deviations, `Pliki spoza kroku:`, matters to decide, and:

- **Commit**, following `references/commit.md` of the contract: propose a message and ask whether to commit. If the current branch is the target, propose a new branch in the same question; after consent, create it and, before the commit, update `Gałąź robocza` in the plan and `Gałąź:` in the next handoff.
- **Start command** for the next entry. Step M (such as `4` or `3b`): `Nowa sesja: /relay-step docs/plans/<slug>/<slug>.STEP{M}.md`. `P*` or `R`: `Nowa sesja: /relay-review docs/plans/<slug>/<slug>.md`.
