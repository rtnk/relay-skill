# Przesunięta baza

Sprawdzenie „Bazowy SHA” zwróciło:

- **„przesuń”** → `Bazowy SHA: <nowy> (<data>; wcześniej <stary>)`. Porażki nowej bazy ustal testami na niej w tymczasowym `git worktree` poza repozytorium i dopisz do `artifacts/baseline.md`; nie da się → dopisz „nieustalone po przesunięciu bazy”. Wyjątek: `git log --oneline $base..$mb` zawiera zmiany tego planu (gałąź scalono do docelowej) → nie przesuwaj, zapytaj o bazę.
- **„zapytaj o bazę”** → odpowiedź zapisz w „Decyzje”; o to samo `$mb` nie pytaj ponownie.

Po wciągnięciu gałęzi docelowej (gdy robocza jest inna) jej pliki nie są rozjazdem:

```bash
git -c core.quotePath=false diff --name-only --no-renames $(git merge-base <HEAD z handoffu> <docelowa>) $(git merge-base HEAD <docelowa>)
```

Sprawdź wtedy kotwice kroku jeszcze raz.
