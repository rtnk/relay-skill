---
name: relay-run
description: Orchestrator of a relay plan - carries out docs/plans/{slug}/{slug}.md from one session, from the next open entry to the final review, or resumes an interrupted run. Gives steps and reviews to subagents, commits as agreed at the start and returns to the user only with questions and blockers. Triggers - "uruchom relay", "wznów relay", "kontynuuj przebieg", "zrealizuj cały plan X", "poprowadź sztafetę", "zrealizuj kroki w subagentach", "relay-run".
---

# relay-run: orchestrator

First load the skill `relay-contract`. If the run is to make commits, also read its `references/commit.md`.

This skill works only in the **main session**, because only the main session talks to the user. If you are a subagent, stop and return: „relay-run wymaga sesji głównej”. The agent `relay-runner` carries out steps, `relay-verifier` the scenarios and `relay-reviewer` the review, the last two by the procedure of `relay-review`.

Do not read or change code, not even for a small step: you work from the plan, the results of the subagents and the check commands, so that your context lasts for the whole plan. Write only in the plan directory; outside it, use only git and the build, test and linter commands from the plan.

## 1. Start gate

1. **Plan:** a path, a slug or „kontynuuj” (the plan whose `artifacts/run.md` has `Stan przebiegu: trwa` or `przerwany`). Read only its header, „Cele”, „Decyzje”, „Otwarte pytania”, „Środowisko i pułapki”, „Zmiany tymczasowe” and „Kolejność prac”.
   - `Status planu: szkic`: stop and give `Nowa sesja: /relay-plan docs/plans/<slug>/<slug>.md`.
   - `korekta: trwa` in „Decyzje”: stop as described in "Order of work" of the contract.
   - `Status planu: zakończony`: if `run.md` still has `trwa`, do section 4; otherwise give the link to „Podsumowanie” and finish.
2. **Earlier run:** if `artifacts/run.md` exists, apply the differences from `references/resume.md` (in this skill's directory).
3. **"Consistency check".** Fix a `BŁĄD` that concerns only the form (link, footer, status); show the others to the user.
4. **Branch and tree:** `git branch --show-current` and `git status --short -uall`.
   - If the branch is not `Gałąź robocza`, ask whether to switch to it or to change the plan header.
   - If files from `Pliki kroku:` of closed steps are uncommitted and the run is to make commits, propose committing them before the loop.
   - For uncommitted files outside the plan directory and outside `Pliki kroku:` of closed steps, ask whether to leave them, commit them separately, or whether the user will remove them. Do not ask about files that the next handoff names as covered by the plan, or files described in „Przebieg” of a `[~]` step; if such a step exists, also ask whether the undescribed files belong to it.
5. **Questions:** one numbered set with recommendations, together with those from points 3 and 4, in the tool for multiple-choice questions if you have one.
   1. **Scope:** up to and including the final review (recommended); up to and including a given entry, such as step 4 or `P1`; only the next entry.
   2. **Commits:** after every step, with the message from its result (recommended, because each step has its own diff and is easy to revert); ask after every step; no commits.
   3. **Branch**, only when the current branch is the target, commits are planned and „Decyzje” has no consent to them there: create a new branch named as in `references/commit.md` of the contract (recommended); stay, which is consent to commits on the target branch.
   4. **Pauses:** only for questions and blockers (recommended); after every entry.
   5. **Open questions** of the plan without `→ D<n>` that concern steps in the scope, so that they do not come back during the run.
6. **Record before you start the loop:**
   - the answers in „Decyzje”, with `→ D<n>` added to the question,
   - the settings in the header of `artifacts/run.md`, with `Stan przebiegu: trwa`,
   - a new branch: `git switch -c <nazwa>`, `Gałąź robocza` in the plan and `Gałąź:` in the next handoff,
   - the files the user decided about in point 4, as in "Changes outside the runner" (section 2).
7. **On the chosen branch:** do the "Base SHA check" from the contract, then make the commits agreed in point 4.

## 2. Loop

Before every pass, determine the next entry from the plan again (contract, "Order of work"), within the scope. Steps from a split and fix steps belong to the scope of the entry they came from.

- `P*` or `R`: section 3.
- An implementation step: points 1–5 below. Take steps one after another, never two step subagents at once, because they share the working tree.
- Nothing left in the scope: section 4.

1. **Handoff.** If the previous step is closed, a missing or `szkic` handoff does not block: the session of the step completes it. If the previous step is open, or for STEP1, it is a blocker. If open questions of the plan without `→ D<n>` concern this step and the user has not seen them yet (for example, the previous step added them), ask them now and record the answers as at the start.
2. **Start `relay-runner`.** The prompt contains only the path of the handoff and „tryb subagenta”; when resuming, also „wznowienie po decyzjach D…” or „wznowienie po przerwaniu”. Add no summaries or hints: knowledge goes through the plan and the handoff.
   The model comes from the agent definition (cheaper). Start the agent on the stronger model, with the parameter `model: opus`, when the step comes back after a failed "Check after a step" or after a `BLOKADA` caused by a red build or tests. Stay with it until this step is closed; the next step uses the model from the definition again.
3. **Wait for the result**, the block `## Wynik kroku` with a status. The subagent may run in the background: until it finishes, do not change files or the branch, do not commit, do not run the build and do not edit the plan. If the user decides something in the meantime, record it after the result.
4. **Write a row in `run.md`**, then act on the status:
   - `WYKONANY` or `CZĘŚCIOWY`: "Check after a step", "Commit", next pass. If „Zmiana założeń kolejnych kroków” is not empty, show it and go on. Pause if the user chose pauses.
   - `PYTANIE`: present the questions from the result with the step, context, options, effects and recommendation. Record the answers in „Decyzje” (`użytkownik`, date) and as an entry in „Przebieg” of the step. Start a new `relay-runner` for the same step.
   - `BLOKADA`: show what is needed and ask which to do: the user does it and reports the result (record it in „Przebieg” and resume the step); for a red build or tests, repeat the step on the stronger model (recommended); skip the step (`references/skip-step.md` of the contract, then "Commit"); „korekta planu”; stop the run.
   - `REVIEW`: determine the next entry again. If the plan points to the same step again, it is a blocker.
5. **„Korekta planu” chosen** (here, in a question from a step or at the review gate): record the decision and the reason in „Decyzje” with `korekta: trwa`, add a row `KIERUNEK` to `run.md` and go to section 4. Do not correct the plan yourself.

**Changes outside the runner.** Record every change in the tree that the current runner did not make (the user's work during a blocker, a file changed during the run, a revert) in „Przebieg” of the nearest open step: the files, where they came from, „zaakceptowane przez użytkownika”. Otherwise the runner reports drift. If no step is open or the next entry is `P*`, record it in „Decyzje” too, so that the reviewer does not take these files for a change outside the plan. Files that are to stay out of the commits also go to `Pliki zaakceptowane` in `run.md`.

### Check after a step

Without reading the code, check that:

- in the plan the step is `[x]` with a note, and its „Przebieg” has `Pliki kroku:`; the next implementation step, if there is one (after `CZĘŚCIOWY`, the new one with the next letter), has a `gotowy` handoff,
- after the last implementation step the plan has `Status planu: gotowy do review`,
- the "Consistency check" passes,
- "Running the tests" from the contract, with the same commands as the step, meets the completion criterion, except for failures accepted in „Decyzje”. Show the summary and the new failures. If the plan has no baseline, ask about the failures,
- the file set since the HEAD of the next `gotowy` handoff equals its `Zmienione od HEAD:`. If it differs, or if „Przebieg” has `Pliki spoza kroku:` (files that appeared without the step) that are not on the accepted list, show the files and ask whether to add them to the commit, to leave them, or whether the user will remove them. Then do "Changes outside the runner".

Fix a mistake that concerns only the form of the plan files. For any other mismatch, do not go on and do not commit. Record a return `BLOKADA` in `run.md` (in „Pytania i odpowiedzi”: `kontrola: <niezgodność>`) and ask which to do: resume the step (recommended); accept it anyway (entry in „Decyzje”); „korekta planu”; stop the run. To resume, set the step back to `[~]` and `gotowy do review` to `w toku`, describe the mismatch in „Przebieg” of the step and start the runner with „wznowienie po decyzjach D…” or „wznowienie po przerwaniu”, on the stronger model.

### Commit

After a passed check, if the policy provides for it:

1. Make sure that the current branch is `Gałąź robocza`. Make the list as in `references/commit.md` of the contract, with the files the user decided to add. If the step also changed a file from the accepted list, ask, because the commit would contain both changes.
2. If the policy is `pytaj`, show the message and the list and ask. After a refusal go on; these files go into the next proposal.
3. Run `git reset` and `git add` from the contract, then `git diff --cached --stat`. If it shows files that must not be added without asking, run `git restore --staged -- <plik>`, remove them from the list (from the plan directory: also exclude them in the commit) and ask.
4. Run `git commit` from the contract with the message from the field `Commit` of the result; if the field is missing, compose the message from the note of the step. If a hook rejects the commit, treat it as a mismatch in "Check after a step"; do not bypass the hook.
5. Write the SHA in `run.md` (it goes into the next commit). If `git status --short -uall` shows anything outside the plan directory and the accepted list, show it and ask as in "Check after a step".

If the list is empty or the policy is no commits, write „bez commita” in `run.md`; the plan files go into the next commit.

### Loop safeguards

Follow `references/safeguards.md` (in this skill's directory) when:

- the same step comes back with `PYTANIE` or `BLOKADA` for the third time (every return counts, also a blocker from the check),
- the same original step gives `CZĘŚCIOWY` for the second time (3, then 3b, then 3c),
- there is no valid „Wynik kroku” from the subagent (crash, limit, another format),
- the same review entry gets the verdict `WYMAGA POPRAWEK` in a third round.

## 3. Review

Load the skill `relay-review` and carry out its procedure in this session for the entry `P*` or `R`; an entry that is `[~]` is resumed where it was interrupted. These are the differences from a review started by the user:

- The gate stays: you ask the user for decisions about findings and for the results of the user's scenarios. If those results do not come yet, the entry stays `[~]`; go to "Finish" (section 4 of this skill) with the state `przerwany`.
- After the round, add a row to `run.md` (entry, round, verdict, decisions). Commit only the plan directory, by the policy and without a separate question unless the policy is `pytaj`; after closing `R`, make this commit only in "Finish".
- Instead of giving a start command, return to the loop, or to its point 5 when „korekta planu” was chosen. Fix steps stand before the review entry, so the next entry points to them; `relay-runner` carries them out, also in `Tryb: lekki`. The review entry, back at `[ ]`, then comes up as the next round.

## 4. Finish

1. In `run.md`, write the last row and `Stan przebiegu: zakończony` (the scope is done) or `przerwany` (stopped, plan correction, waiting for the user's scenarios).
2. If the scope is done or you are waiting for the user's scenarios, commit the plan directory by the policy; give its SHA only in the answer.
3. Tell the user briefly: steps done and skipped, decisions made during the run, commits (SHA) or the list of uncommitted files, the review verdict, scenarios waiting for the user, the link to „Podsumowanie”, what is left.
4. If something is left, give the commands:
   - after „korekta planu”: `Nowa sesja: /relay-plan korekta docs/plans/<slug>/<slug>.md — <powód>`, then `/relay-run docs/plans/<slug>/<slug>.md`,
   - otherwise: `/relay-run docs/plans/<slug>/<slug>.md`.

## `artifacts/run.md`

A new run of the same plan updates the header and adds rows to the same table.

```markdown
# Przebieg: <slug>

Stan przebiegu: trwa | zakończony | przerwany
Zakres: <do review końcowego | do wpisu … | tylko wpis …>
Commity: <po każdym kroku | pytaj | bez commitów>
Pauzy: <pytania i blokady | po każdym wpisie>
Gałąź: `<gałąź robocza>`
Pliki zaakceptowane: <niezacommitowane pliki zostawione za zgodą użytkownika | brak>

| Data | Krok | Zwrot nr | Status | Pytania i odpowiedzi | Commit |
|---|---|---|---|---|---|
| <data> | 3 | 1 | PYTANIE | Q3.1 → D7 | — |
| <data> | 3 | — | WYKONANY | — | `<sha>` |
| <data> | P1 | — | runda 1: WYMAGA POPRAWEK | R1-1 → D8, krok 3b | `<sha>` |
```

„Zwrot nr” counts the returns `PYTANIE` and `BLOKADA` of a step since the last decision about the direction. Statuses that do not come from „Wynik kroku”: `BRAK WYNIKU`, `POMINIĘTY`, `KIERUNEK` (the choice goes to „Pytania i odpowiedzi”). Fill in „Commit” after the check and the commit: the SHA, „bez commita”, or „—” for a return.
