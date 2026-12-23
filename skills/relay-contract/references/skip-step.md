# Skipping a step

The user decides. A step without a handoff has nothing to leave behind: go straight to point 3 and do not write `Pliki kroku:`.

1. **Determine the files of the step** if it has no `Pliki kroku:` yet. If there was a commit after every earlier step, they are the output of `git status --short -uall` without the plan directory and files accepted by the user. Otherwise they are the file set since the HEAD in its handoff, without its `Zmienione od HEAD:`, plus the files named in its „Przebieg”.
2. **Ask what to do with them:**
   - keep them, all or the files the user names,
   - revert them: after the user confirms the list, `git restore --staged --worktree -- <pliki>` and deletion of new files, only under the rule "Reverting changes" from the contract.
3. **Record it:** the decision in „Decyzje”; in the „Przebieg” of the step, in one line, `Pliki kroku:` with what is left, or „brak”; the step as `[-]` with the reason. If it was the last implementation step, set `Status planu: gotowy do review`.
4. **If changes are left,** do "Consistency check" and "Running the tests". If there are new failures, ask whether to revert the changes or keep them (record the failures and the step that will fix them in „Decyzje”). The commit message says that the step was skipped and the changes are partial.
