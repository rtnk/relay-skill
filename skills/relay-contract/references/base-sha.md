# Moved base

What to do with the result of the base SHA check:

- **„przesuń na …”:** set `Bazowy SHA: <nowy> (<data>; wcześniej <stary>)`. Find out the failures of the new base by running the tests on it in a temporary `git worktree` outside the repository and add them to `artifacts/baseline.md`; if that is impossible, add „nieustalone po przesunięciu bazy”. Exception: if `git log --oneline $base..$mb` contains changes of this plan (the branch was merged into the target), do not move the base; treat it as „zapytaj o bazę” below.
- **„zapytaj o bazę”:** ask, and record the answer in „Decyzje”. Do not ask again about the same `$mb`.

After the target branch has been merged into a different working branch, its files are not drift:

```bash
git -c core.quotePath=false diff --name-only --no-renames $(git merge-base <HEAD z handoffu> <docelowa>) $(git merge-base HEAD <docelowa>)
```

In that case check the anchors of the step once more.
