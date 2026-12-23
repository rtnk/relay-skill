---
name: relay-review
description: Independent review of a relay plan docs/plans/{slug}/{slug}.md - final, intermediate after a step, or on request. Has the scenarios and the diff checked by separate agents, saves reports in review/, collects the user's decisions, then adds fix steps or closes the plan with a summary. Also resumes an interrupted review and has a plan checked before its start. Triggers - "zrób review planu X", "review po kroku N", "podsumuj plan X", "zamknij plan X", "wznów review", "relay-review", or a plan with the status „gotowy do review” or „w review”.
---

# relay-review: independent review and summary

First load the skill `relay-contract`. If the plan has scenarios, also read its `references/scenarios.md`.

This skill works only in the **main session**, because the review has a decision gate and only the main session talks to the user. If you are a subagent, stop and return: „review wymaga sesji głównej”. When `relay-run` carries out the review, section 3 of `relay-run` lists the differences.

The review is independent of what the implementers say: the agent gets the plan and the diff, not your conclusions.

## Review entry and note

- **Entry** `P*` or `R`: from `[ ]` to `[~]` (a round is running or waiting for decisions) to `[x]`. After a decision to fix, a correction or a decision to do another round it returns to `[ ]`. A `P*` with no steps left after it becomes `[-]`. Fix steps go directly before the entry; after them the same entry is carried out as the next round.
- **The round number `K`** is common to the whole plan: the highest number in `review/review_r*.md` plus 1.
- **Note**, a separate line for each round. At the start: `Runda K: trwa; drzewo: <odcisk>` (for a split review followed by `; części: A, B: <ścieżki>…`). After the report is saved: `Runda K: [raport](review/review_r{K}.md), [scenariusze](review/scenarios_r{K}.md), drzewo: <odcisk>, werdykt: …, decyzje: oczekują | D7–D9 | brak`. Include the link to the scenarios only if they were performed. While waiting for the user, end the note with `, scenariusze użytkownika: oczekują`.
- **`HEAD po review:`** in a `P*` that is being closed is the SHA from the field „Zakres” of the report, so that commits made after the review get into the diff of the next round. If there are uncommitted changes outside the plans directory, write `brak — niezacommitowane zmiany`; if a part of the review did not come back, `brak — obszar bez review`.

## 1. Determine what to do

Read the plan header and „Kolejność prac”. Use the first case that matches (files from `references/` are in this skill's directory):

- `Status planu: szkic`: stop and point to `relay-plan`.
- `Status planu: zakończony`: say so, point to „Podsumowanie” and finish.
- `korekta: trwa` in „Decyzje”: stop as described in "Order of work" of the contract.
- No implementation step is `[~]`, `[x]` or `[-]`: the review concerns the plan itself; follow `references/before-start.md`.
- A `P*` or `R` entry is `[~]`: follow `references/resume.md`.
- An implementation step is `[~]`: a review is possible only after it is closed; give the `/relay-step` command for this step and finish.
- The first `[ ]` is `P*` or `R`: a round for this entry, section 2.
- The first `[ ]` is an implementation step:
  - the user asked for a review: do a round on request. Before this step, insert an entry `P{n}` (first free number, format from the plan template) that covers the steps closed since the previous `P*` and the goals that can be checked after them; then section 2,
  - the user asked for a summary or for closing the plan: list the open steps and ask whether to do an intermediate review now, to skip the steps (`references/skip-step.md` of the contract) or to go back to implementation.

## 2. Prepare the round

1. If the current branch is not `Gałąź robocza`, ask. Do the "Base SHA check" from the contract before you compute the diff. If the base has moved, update `artifacts/baseline.md` as the contract says; the reviewer does not count failures recorded there as not established as new ones.
2. Determine `SHA od`, the start of the diff to read. It is `HEAD po review` from the last `[x]` entry `P*`, if that contains a SHA and `git merge-base --is-ancestor <Bazowy SHA> <HEAD po review>` exits with code 0. In every other case it is `Bazowy SHA`.
3. Measure the diff: `git diff --shortstat <SHA od> -- :/ ':/!docs/plans'`, and the untracked files: `git ls-files --others --exclude-standard --full-name -- :/ ':/!docs/plans'`. Above roughly 1500 changed lines or 40 files, split it as in `references/split.md`.
4. Compute the "Tree fingerprint". Then in one write of the plan: the entry `[~]`, `Status planu: w review`, and the starting note, for a split review with the list of parts, such as `Runda K: trwa; drzewo: 3f2a9c1…; części: A, B: src/api, C: src/ui`.
5. Keep the output of `git status --short -uall` for a comparison after the review.

### Tree fingerprint

A hash of the content of all files outside the plans directory, including uncommitted and untracked ones; committing the same content does not change it. If the variable is not expanded, use this skill's directory.

```bash
bash "${CLAUDE_SKILL_DIR}/../relay-contract/scripts/relay-tree.sh" docs/plans/<slug>
```

**The code has changed** when the fingerprint differs from the one in the note of the round and `git diff --name-only <z noty> <bieżący>` shows anything except files listed only in `Pliki spoza kroku:` in „Przebieg” of a step (they appeared without the step: the user's changes, build output) or accepted by the user. If this diff fails (another clone), treat the code as changed. If the note has no `drzewo:`, ask whether anything has changed since the review. If the script warns about a submodule (exit code 3), the fingerprint does not cover the changes inside it: do not treat the code as unchanged, show the submodule and ask.

## 3. Order the scenarios and the review

First the scenarios, then the reviewer, who uses their results. A failed scenario does not stop the review; everything goes to one gate.

### Scenarios

Skip them when the plan has `(brak)` in „Scenariusze” or the `P*` entry has no field `scenariusze:`. In an older plan without this subsection, ask once at `R` whether to add them with „korekta planu” or to close without them (the decision goes to „Decyzje”).

Start the agent `relay-verifier`; the prompt contains only:

```
Plan: docs/plans/<slug>/<slug>.md
Runda: <K>
Drzewo: <odcisk>
Scenariusze: <agenta: w R wszystkie, w P* z wpisu | brak>[; potem: <tylko w kolejnej rundzie R>]
Użytkownika: <w R wszystkie | brak>
```

The next round of the same entry does not go through all scenarios at once; divide them as in "Scenarios in the next round" of `references/fix-round.md`.

If the report has no row for an ordered scenario (other than one after `potem:` left out because of a failure), order it once more; if it is still missing, enter `niesprawdzony` with the reason.

### Review

Start the agent `relay-reviewer`. The prompt contains only these fields, without your own judgements, summaries of steps or hypotheses:

```
Plan: docs/plans/<slug>/<slug>.md
Bazowy SHA: <sha>
SHA od: <sha>
Runda: <K>
Tryb: końcowy | pośredni: kroki <M>–<N>; cele: <numery>
Część: całość | A: cele i granice | B: obszar <ścieżki>
Scenariusze: docs/plans/<slug>/review/scenarios_r<K>.md
Poprzedni raport: docs/plans/<slug>/review/review_r<J>.md — sprawdź poprawki znalezisk i regresję
```

Add the line `Scenariusze:` if that report exists, and the last line only in the next round of the same entry; `J` is its previous round.

The agent runs in the background. Wait for the result (for a split review, for all parts) and until then change nothing in the working tree except for saving the reports of the parts.

If the agent does not return a report in its format (crash, limit), start it once more with the same prompt. If this happens again, ask whether to try later (the entry stays `[~]` and `references/resume.md` completes the round) or, when an area `B`… is missing, to save the summary without it: the area goes to „Niezweryfikowane” and the verdict is at most `GOTOWE Z UWAGAMI`. Do not close the round without part `A`.

## 4. Save the report

1. After the scenarios and again after the review, compare `git status --short -uall` with the output from before the round, ignoring `review/` and `artifacts/scenarios_r{K}/`, and the tree fingerprint with the note. Show any difference to the user at once; do not undo anything yourself.
2. Save the report unchanged in `review/review_r{K}.md` (create `review/` if needed). For a split review, save the parts and the summary as in `references/split.md`.
3. Replace the note of the round with the full one, with `decyzje: oczekują`.

## 5. Gate: the user's decision

Show the verdict, the result of every scenario and the lines `Zmienione w kroku N` from „Scenariusze”. Then ask one set of numbered questions, each with the ID of the finding, a recommendation and the effects of the options:

- **findings `blokujące` and `istotne`**, each separately: „poprawić teraz”, accept or defer; in an intermediate review, defer either to step N or outside the plan,
- **goals and conditions that were not verified**, each separately: the user checks and reports the result, check it in a fix step, or accept it without verification,
- **a scenario `nie działa`**, together with the reviewer's finding about it, with one more option: change the scenario,
- **a scenario `niesprawdzony`** (one question for a common cause; it replaces the question about the goal): give access, check in another way, make it the user's scenario (with the reason in the plan), accept without checking, and in `P*` also leave it for `R`,
- **findings `drobne`** together: their number, the list of IDs and one question.

The same finding from several parts is one question with all its IDs. If there is nothing to decide, skip the questions and write `decyzje: brak`.

If a fix requires changing the goals, the limits or an existing decision, add the option „korekta planu”. If the user chooses it, record the decisions (the correction with `korekta: trwa`), set the review entry to `[ ]` and `Status planu: w toku`, and give the command `Nowa sesja: /relay-plan korekta docs/plans/<slug>/<slug>.md — <powód>`. Skip section 6. List the other findings marked „poprawić teraz” with their IDs in `<powód>`, so that the correction adds steps for them.

Record the answers in one write of the plan: entries in „Decyzje” (ID, a one-sentence description of the finding, the decision, a link to the report; this tells the next reviewer what is already settled) and `decyzje: D…` in the note of the round. Add findings deferred to step N to its entry and handoff. An accepted scenario result gets a remark in the report, such as `niesprawdzony → D9`.

If nothing is to be fixed and an answer unblocked or changed a scenario, order only that scenario from `relay-verifier` in the same round and return to the gate; the review is not repeated.

## 6. Fixes: add steps

Follow `references/fix-round.md`: fix steps in the plan, the handoff of the first one, and the review entry back to `[ ]`. In `Tryb: lekki`, load the skill `relay-step`, carry out these steps at once in this session, and then start the next round from section 2.

## 7. No fixes: close the entry

First check the tree fingerprint. If the code has changed since the review, say in which files and propose the next round instead of closing (entry `[ ]`, section 2). If the user does not want it, record the files and the consent in „Decyzje” and then close the entry.

**Results from an earlier round.** If the report in `R` has the agent's rows „z rundy J” without `→ D<n>`, and something other than tests and documentation has changed since that round, order these scenarios from `relay-verifier` now, in the same round, and replace the rows. If one of them fails, go to the gate in section 5.

**The user's scenarios** are the rows `oczekuje` in the report. Ask for them only now, when nothing is left to fix. Add `, scenariusze użytkownika: oczekują` to the note, show the whole section „Scenariusze użytkownika” from the report and ask for all results at once, in the conversation or in the fields `Wynik:` in the file. Copy the answers to the table (evidence: `użytkownik, <data>`) and remove the remark from the note.

- For `nie działa` or „nie sprawdzam” (which means `niesprawdzony`), write `decyzje: oczekują` in the note and go to the gate in section 5. After the fixes, ask which of the already confirmed scenarios to repeat, with a recommendation based on the scope of the fixes; copy the others with „z rundy J”.
- If there is no answer, the entry stays `[~]` and the plan `w review`; finish with the command `/relay-review docs/plans/<slug>/<slug>.md`.

**`P*`:** in one write `[x]`, `HEAD po review:` as in "Review entry and note", and `Status planu: w toku`, or `gotowy do review` when all implementation steps are closed.

**`R`:** at the end of the plan, add the section `## Podsumowanie`:

- changes in the steps (from the notes in „Kolejność prac”),
- goals reached or not, with evidence from the reports (before and after, where it can be measured),
- scenario results with a link to the last report; name accepted failures and unchecked scenarios explicitly,
- deviations from the plan and the user's decisions,
- findings accepted and deferred in all rounds, with links to the reports in `review/`,
- what was left out of scope and proposed further steps,
- pitfalls from „Środowisko i pułapki” worth moving to the repository conventions, as a proposal, without changing those files.

Then in one write: the entry `[x]` and `Status planu: zakończony`.

## 8. Finish

Run the "Consistency check". Give the verdict, the link to the report (and to the summary), a proposed commit message with the question whether to commit (`references/commit.md` of the contract) and, if the plan continues, the start command for the next entry: `Nowa sesja: /relay-step docs/plans/<slug>/<slug>.STEP{N}.md` or `/relay-review docs/plans/<slug>/<slug>.md`.
