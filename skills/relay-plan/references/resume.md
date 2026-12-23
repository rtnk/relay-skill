# Wznowienie planowania

Plan ma `Status planu: szkic`, więc żaden krok nie jest rozpoczęty.

1. Przeczytaj plan, istniejące handoffy, `artifacts/` i `review/plan_check.md`. Zapisanych ustaleń nie analizuj od nowa.
2. Sprawdź stan repozytorium:
   - bieżąca gałąź inna niż `Gałąź robocza` → zapytaj, na której planować,
   - `git diff --name-only <Bazowy SHA> HEAD -- :/ ':/!docs/plans'` zwraca pliki albo błąd → ustaw `Bazowy SHA` na bieżący HEAD, sprawdź ponownie kotwice w tych plikach, powtórz stan wyjściowy i odśwież „Stan repozytorium” w STEP1, jeśli już jest. Wyjątek: te commity to zmiany, które plan ma obejmować → baza zostaje,
   - niezacommitowane zmiany, o których plan nie mówi → jak w punkcie 2 procedury `relay-plan`.
3. Kontynuuj procedurę `relay-plan` od pierwszego punktu bez kompletnego wyniku:

   | Czego brakuje | Punkt |
   |---|---|
   | linia `Stan wyjściowy:` albo `Aplikacja:` niewypełniona | 4 |
   | linia `Do rozpoznania:` albo pola `<…>` w „Jak to działa teraz” lub „Problemy” | 5 |
   | odpowiedź na pytanie, na które punkt 6 każe poczekać | 6 |
   | pola `<…>` w pozostałych sekcjach planu | 7 |
   | handoff kroku 1 albo jego sekcje | 8 |
   | nic; jest `review/plan_check.md` → zacznij od braków spoza linii `Poprawione:` | 9 |
   | zgoda na scenariusze w „Decyzje” | 10 |
