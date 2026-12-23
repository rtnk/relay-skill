# Resuming planning

The plan has `Status planu: szkic`, so no step has been started.

1. Read the plan, existing handoffs, `artifacts/` and `review/plan_check.md`. Do not repeat the analysis of recorded findings.
2. Check the state of the repository:
   - if the current branch is not `Gałąź robocza`, ask on which one to plan,
   - if `git diff --name-only <Bazowy SHA> HEAD -- :/ ':/!docs/plans'` returns files or an error, set `Bazowy SHA` to the current HEAD, check the anchors in these files again, repeat the baseline and refresh „Stan repozytorium” in STEP1, if it exists. Exception: if these commits are the changes the plan is to cover, the base stays,
   - treat uncommitted changes that the plan does not mention as in point 2 of the procedure in `relay-plan`.
3. Continue the procedure of `relay-plan` from the first point without a complete result:

   | What is missing | Point |
   |---|---|
   | the line `Stan wyjściowy:` or `Aplikacja:` is not filled in | 4 |
   | the line `Do rozpoznania:` exists, or fields `<…>` in „Jak to działa teraz” or „Problemy” | 5 |
   | the answer to a question for which point 6 says to wait | 6 |
   | fields `<…>` in other sections of the plan | 7 |
   | the handoff of step 1, or some of its sections | 8 |
   | nothing; if `review/plan_check.md` exists, start with the gaps not listed in `Poprawione:` | 9 |
   | consent to the scenarios in „Decyzje” | 10 |
