# Splitting a large diff into parts

Start several reviewers at once; each gets its own line `Część:` in the prompt. Only part `A` gets the scenario report.

- `A: cele i granice`: goals, conditions, scope, temporary changes, notes of the implementers. It is the only part that runs the build and the tests.
- `B`, `C`…: one agent for each area (module, layer), each below the threshold from section 2 of `relay-review`: the full diff of its paths, without the build and the tests.
- The areas do not overlap and together cover all files since `SHA od`, including untracked ones. Check this: the file set (contract) computed separately for the paths of each area (`':/<ścieżka>'` instead of `:/`) and put together must give the whole set without repetitions. Files deleted or moved between areas are the easiest to miss.
- Start all parts in parallel.

## Summary

Save the report of each part unchanged as soon as it comes back, in `review/review_r{K}_A.md`, `_B.md`…, and the summary in `review/review_r{K}.md`:

```markdown
# Review: <slug> — runda <K> (zestawienie)

Werdykt: <najgorszy z części>
Zakres: `git diff <SHA od>` — <liczba> plików bez katalogu planów; HEAD: `<sha z części>`

| Część | Zakres | Werdykt |
|---|---|---|
| [A](review_r<K>_A.md) | cele i granice | <…> |
| [B](review_r<K>_B.md) | <ścieżki> | <…> |

## Znaleziska

<jedna tabela: wiersze ze wszystkich części przepisane bez zmian>

## Niezweryfikowane

<pozycje ze wszystkich części przepisane bez zmian; część, która nie wróciła>
```
