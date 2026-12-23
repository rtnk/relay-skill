# Branch and commit

- Commit only at the user's request, with a message in the repository's format. When the user drives the relay: at the end of planning, of each step and of each review, propose a message and ask; if the next session starts in another clone or in the cloud, remind the user that a push is needed too. In `relay-run`, the orchestrator commits according to the policy agreed at the start.
- Step commits do not go to the target branch without explicit consent. If the current branch is the target, propose a new one: `relay/<slug>`, or a name that follows the repository's convention. After creating it, update `Gałąź robocza` in the plan.
- What to commit: `Pliki kroku:` of this step and of earlier steps not committed yet, but only files shown by `git status --short -uall`. Check this again after `git reset` and drop paths that are no longer shown. Always give the paths, because the index may contain the user's files. Do not leave out `reset`: a deletion or a move that is already in the index makes `git add` fail.

  ```bash
  git reset -q -- <lista> docs/plans/<slug>
  git add -A -- <lista> docs/plans/<slug>
  git commit -m "<komunikat>" -- <lista> docs/plans/<slug>
  ```

- Do not add secrets, large or binary files or build output; ask first. If such a file is in the plan directory, exclude it in the commit as well: `':!<plik>'` (in `artifacts/`, leave a path and a description instead of a large file).
