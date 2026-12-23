---
name: relay-contract
description: Shared rules of the relay skills for multi-step changes - layout of docs/plans/{slug}/, statuses, templates and check scripts. Loaded by the other relay skills and the relay-runner agent. Use it on its own only when the user asks about the plan or handoff format ("format planu", "format handoffu") or wants the consistency of plan files checked ("sprawdź spójność planu").
---

# relay-contract: shared rules

A relay is a chain of fresh sessions: `relay-plan` writes the plan and the first handoff, `relay-step` does one step and writes the next handoff, `relay-review` orders the scenarios and an independent review, then closes the plan or adds fix steps. The user starts each session, or `relay-run` drives them all.

**Language.** These instructions are in English, but write plan files, reports, questions and replies to the user in the language of the existing documents in `docs/plans/`, Polish by default. Polish texts in backticks and in „…” are literal: never translate them, only fill in `<…>`, `{…}` and the letters N, K, J, M. They name things in the plan files, while English names are sections of these instructions. Plan files point to four parts of this contract in Polish: „Uruchomienie testów” ("Running the tests"), „Kontrola spójności” ("Consistency check"), „Wycofanie zmian” ("Reverting changes") and „Scenariusze” (`references/scenarios.md`).

**Paths.** `references/…` and `scripts/…` are relative to this skill's directory, `artifacts/…`, `review/…` and handoffs `<slug>.STEP{N}.md` to the plan directory `docs/plans/<slug>/`, everything else to the repository root. Run git commands from the root.

Read a file from `references/` only when you need it:

| File | When |
|---|---|
| `plan-template.md`, `handoff-template.md` | you write a plan or a handoff, or repair a footer |
| `commit.md` | you propose or make a commit, or create a branch |
| `skip-step.md` | the user wants to skip a step (`[-]`) |
| `scenarios.md` | you write, change or settle scenarios |
| `base-sha.md` | the base SHA check does not print „bez zmian”, or the target branch was merged in |
| `files.md` | you do not know where something is or who writes it |

## Statuses

- **Plan:** `Status planu:` in the header goes `szkic` → `w toku` → `gotowy do review` → `w review` → `zakończony`. After an intermediate review it returns from `w review` to `w toku`, or to `gotowy do review` when all implementation steps are closed. It also returns to `w toku` after a decision to fix findings, when a correction adds a step, and when the check in `relay-run` reopens a step. Only `relay-plan` works on a `szkic` plan; the other skills stop and point to it.
- **Mode:** `Tryb:` in the plan header. `pełny`, also when the line is missing: every step runs in a fresh session. `lekki`: one implementation step, with the plan, the step, the review and the fixes in one session; if the step does not fit in it, change the mode to `pełny`.
- **Entry in „Kolejność prac”:** the only source of the status of a step or a review. `[ ]` planned, `[~]` in progress (at most one), `[x]` done, `[-]` cancelled (with the reason). Closed means `[x]` or `[-]`. A step goes back from `[x]` to `[~]` after a failed check in `relay-run`, and from `[~]` to `[ ]` when a correction puts another step before it.
- **Handoff:** `Handoff: gotowy` in its header means the step can be carried out. Only the nearest step has one: `relay-plan` writes STEP1, and each step writes the next one while closing. Later steps have no file yet; `Handoff: szkic` (an older plan, or after a correction) means the same as no file.

## Order of work

- Implementation steps are numbered `N.`; a step inserted between existing implementation steps, or the rest of a split step, takes the same number and the first free letter (`3b` after `3`, `3c` after `3b`). Never renumber. Intermediate reviews are `P1.`, `P2.`…, the final one is `R.`; they have no handoffs, and `relay-review` maintains their entries and notes.
- `Notatki:` in the entry of a step without a handoff holds the anchors, values and findings it needs that are in no other plan section. Whoever writes the handoff moves them there and puts the `Handoff:` link in their place.
- **Next entry:** the first `[~]`, or the first `[ ]` when there is none. `relay-review` carries out `P*` and `R`. If „Decyzje” has an entry with `korekta: trwa`, do not implement or review anything; give the user `/relay-plan korekta docs/plans/<slug>/<slug>.md`.

## Repository state

**File set.** The result is the same before and after a commit:

```bash
{ git -c core.quotePath=false diff --name-only --no-renames <SHA> -- :/ ':/!docs/plans'
  git -c core.quotePath=false ls-files --others --exclude-standard --full-name -- :/ ':/!docs/plans'; } | sort -u
```

`:/` is the repository root; `.` in a subdirectory would silently give an incomplete list. If the plans are not in `docs/plans`, exclude their directory instead, also in review diffs. State of the working tree: `git status --short -uall`.

A handoff records the state when it was handed over: branch, HEAD, date and `Zmienione od HEAD:` (the file set since that HEAD, or „brak”).

**Drift** is only one of these:

- the current branch is not `Gałąź robocza` from the plan header,
- the file set since the handoff's HEAD differs from the recorded list,
- the handoff's HEAD does not exist,
- an anchor from „Pliki i symbole” without the remark „do utworzenia” does not exist and cannot be located unambiguously.

Not drift: a new commit with the same files; when resuming a step, files described in its „Przebieg” or „Pliki i symbole”; differences accepted by the user and recorded in this step's „Przebieg”; files merged in from the target branch (`references/base-sha.md`). On drift, describe it and ask. In an older plan without these fields, compare the branch with the handoff and the files with `Niezacommitowane:`.

**Base SHA check.** `Bazowy SHA` in the plan header is the reference point of the review. Check it at the start of a step, a review and a run, unless the plan has no `docelowa` field or the working branch is the target (ignoring the remote prefix). If the target is remote, run `git fetch` first; if that is impossible, use the local state:

```bash
base=$(git rev-parse <Bazowy SHA>); mb=$(git merge-base HEAD <docelowa>)
if git merge-base --is-ancestor $mb $base; then echo "bez zmian"
elif git merge-base --is-ancestor $base $mb; then echo "przesuń na $(git rev-parse --short $mb)"
else echo "zapytaj o bazę"; fi
```

For any result other than „bez zmian”, follow `references/base-sha.md`.

**Reverting changes.** Only after the user has confirmed the list of files, and only in files without other uncommitted changes (from earlier steps or the user). Never run `git restore` or `git checkout` on a file that has such changes: the user reverts it and you wait for confirmation.

## Decisions and questions

- „Decyzje” is a register `D1, D2…` with the author `użytkownik` or `agent`. A step adds its own decisions as `agent`, within what it may change itself; only the user changes existing ones. An entry there overrides a handoff that calls the matter open.
- When the user chooses „korekta planu”, add the reason to „Decyzje” with the marker `korekta: trwa`; `relay-plan` removes the marker after the correction.
- Questions to the user are numbered, with a recommendation and the effect of each option. IDs: `Q<n>` for open questions of the plan, `Q<N>.<n>` for questions from step N (such as `Q3.1`). Record the answer as a `D…` entry in „Decyzje”; an open question of the plan stays, with `→ D<n>` added.
- **A step may change these itself, with a note:** how it reaches its own goal; entries, anchors, values and `Notatki:` of later steps, within their goals; splitting itself; the conditions and actions of a scenario when only the way to perform it changed (add `- Zmienione w kroku N: <co>` at the end of its block).
- **These need the user's decision:** a change of behaviour, a public contract or existing tests (changing or removing assertions or cases; new tests need no consent); „Cele”, „Co musi zostać zachowane”, „Poza zakresem” and existing decisions; the expected result or performer of a scenario, adding or removing one; adding, removing or reordering later steps or changing their goals (the option „korekta planu”, carried out by `relay-plan`).

## Baseline and completion criterion

`artifacts/baseline.md` holds the build, test and linter commands, a summary, the existing failures and the number of warnings at `Bazowy SHA`. The plan links to it in the `Stan wyjściowy:` line of „Środowisko i pułapki”. The criterion for a step, a check and a review is: **the build passes and there are no new test failures, errors or warnings compared with the baseline.** Failures recorded in this file or accepted by the user in „Decyzje” do not block. A step that fixes a recorded failure adds „naprawione w kroku N” next to it; from then on that failure counts as new.

**Running the tests.** Always run the full build, tests and linter this way, with the commands copied literally from „Środowisko i pułapki”:

```bash
bash "${CLAUDE_SKILL_DIR}/scripts/relay-tests.sh" docs/plans/<slug> '<build>' '<testy>' '<linter>'
```

The script stores the result with a fingerprint of the tree, so the step, the check in `relay-run` and a `P*` review get the stored result for the same code instead of repeating the tests. It prints the end of the log; open the whole log only when that is not enough to compare with the baseline. Put `--force` before the path when something outside the fingerprint has changed (ignored files, installed dependencies, a database, a service) or when a test is unstable.

## Consistency check

```bash
bash "${CLAUDE_SKILL_DIR}/scripts/relay-check.sh" docs/plans/<slug>
```

If the variable is not expanded, use this skill's directory. Fix every `BŁĄD` (exit code 1) before you go on; judge each `UWAGA`. Unfilled fields in a `szkic` plan or handoff are not checked, so run the check again after you set `w toku`.

## Common rules

- **Self-sufficiency.** A session without this conversation must be able to start from the handoff and the plan alone. If you know something it would have to discover (a command, a workaround, a place in the code), write it down.
- **One place for knowledge.** Pitfalls, decisions and temporary changes are in the plan; a handoff adds only what concerns its step.
- **Anchors.** Refer to code as `ścieżka` → `Symbol` (class, method, function, key), with a line number only as a hint („ok. l. 120”). Mark a claim without an anchor „do potwierdzenia w kroku N”. Write code identifiers in backticks.
- **Do not predict results.** Report actual ones, including failures; mark uncertain values for verification. Take the date from `date +%F`.
- Repository conventions (`CLAUDE.md`, `AGENTS.md`, `docs/conventions/` and similar) take precedence over the templates.
