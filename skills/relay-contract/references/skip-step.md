# Pominięcie kroku

Decyduje użytkownik. Krok bez handoffu nie ma czego zostawić: od razu punkt 3, bez `Pliki kroku:`.

1. **Ustal pliki kroku**, który nie ma jeszcze `Pliki kroku:`. Gdy commit był po każdym wcześniejszym kroku: `git status --short -uall` bez katalogu planu i plików zaakceptowanych przez użytkownika. W pozostałych przypadkach: zestaw plików od HEAD z jego handoffu bez jego `Zmienione od HEAD:`, plus pliki wymienione w jego „Przebieg”.
2. **Zapytaj, co z nimi:**
   - zostawić — całość albo wskazane pliki,
   - wycofać — po potwierdzeniu listy `git restore --staged --worktree -- <pliki>` i usunięcie nowych. Tylko wg zasady „Wycofanie zmian” z kontraktu.
3. **Zapisz:** decyzja w „Decyzje”; w „Przebieg” kroku `Pliki kroku:` z tym, co zostało, albo „brak”; krok `[-]` z powodem. Był to ostatni krok realizacyjny → `Status planu: gotowy do review`.
4. **Zostały zmiany** → „Kontrola spójności” i „Uruchomienie testów”; nowe porażki → zapytaj: wycofać zmiany czy zostawić (porażki i krok, który je naprawi, w „Decyzje”). Komunikat commita mówi, że krok pominięto, a zmiany są częściowe.
