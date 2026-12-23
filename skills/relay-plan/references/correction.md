# Korekta planu w toku

Punkty „procedury” to punkty z `relay-plan`, a sekcje w cudzysłowach bez pliku — z kontraktu.

Wejście: plan i powód — z polecenia, z „Decyzje”, z pytania w „Przebieg” kroku, z `artifacts/run.md` albo z `review/plan_check.md`. Powód niejasny i nie ma niedokończonej korekty (punkt 1) → jedno pytanie.

- `w toku` → punkty niżej.
- `gotowy do review` → tak samo; dodany krok przywraca `w toku`.
- `w review` → raport bieżącej rundy jest zapisany: kroki wstaw przed tym wpisem review, w nocie rundy wpisz `decyzje: D<n>`, wpis cofnij na `[ ]`, a plan na `w toku`. Raportu nie ma → najpierw dokończ rundę w `relay-review`.
- `zakończony` → nowy plan z linkiem „Poprzedni plan”.

1. **Przeczytaj** plan, noty i „Przebieg” kroków, których dotyczy powód, oraz handoffy otwartych kroków. W „Decyzje” jest korekta z listą zmienianych wpisów: plan albo handoffy jeszcze jej nie odzwierciedlają → dokończ ją od punktu 4; odzwierciedlają, ale ma `korekta: trwa` → od punktu 5. Sam wybór „korekta planu” bez takiej listy to dopiero powód.
2. **Sprawdź stan** wg „Stan repozytorium” względem ostatniego gotowego handoffu i jego „Przebieg”. Rozjazd → zapytaj, zanim zapiszesz nowy stan w handoffie.
3. **Przeanalizuj tylko dotknięty obszar** (zasady z punktu 5 procedury) i przedstaw propozycję: co zmienia się w Celach, warunkach, scenariuszach, zakresie i krokach (dodane, zmienione, anulowane, kolejność), dlaczego, jaka jest alternatywa i co z częściowymi zmianami kroku `[~]` — zostawić czy wycofać (pokaż listę plików). Decyzję użytkownika z listą zmienianych wpisów zapisz w „Decyzje” z dopiskiem `korekta: trwa` przed zmianą innych plików; decyzja, którą zastępuje, zostaje z dopiskiem `→ D<n>`. Poprawki, które wg „Decyzje i pytania” nie wymagają decyzji (np. kotwice i opisy z `review/plan_check.md`), wprowadź bez pytania.
4. **Wprowadź zmiany.**
   - Zamkniętych kroków, ich not i handoffów nie ruszaj; ich wynik poprawia nowy krok.
   - Nowy krok → numer albo litera wg „Kolejność prac” i `Notatki:` we wpisie; dziel oszczędnie, wg „Podział na kroki” z procedury. `Tryb: lekki`, a otwartych kroków jest więcej niż jeden → zmień na `pełny`. Zmiana kolejności → przestaw wpisy, numery zostają. Anulowany → wg „Pominięcie kroku”; plik handoffu, jeśli jest, zostaje.
   - Krok `[~]`, który zostaje → popraw jego handoff poza „Stanem repozytorium”, a w „Przebieg” dopisz `korekta planu: D<n>` i co dalej z częściowymi zmianami. Inny krok ma być przed nim → cofnij go na `[ ]`.
   - Wycofanie częściowych zmian wpisz z potwierdzoną listą plików jako pierwszy punkt „Kroki” najbliższego otwartego kroku (nie ma żadnego → dodaj krok), z zasadą „Wycofanie zmian” z kontraktu; korekta nie zmienia kodu.
   - Dostosuj sekcje planu, których dotyczy decyzja, kolumnę „Krok” w „Problemy”, otwarte pytania, scenariusze (usunięty znika z planu, a jego numer zostaje w decyzji; nowy dostaje kolejny; plan bez linii `Aplikacja:` → punkt 4 procedury) oraz zakres i cele otwartych `P*`; `P*`, po którym nie ma już kroków, anuluj. `Bazowy SHA` i stan wyjściowy zostają.
   - Handoff najbliższego otwartego kroku: wszystkie sekcje, bieżący „Stan repozytorium” (poza krokiem `[~]`), `gotowy`. Dalszym krokom popraw `Notatki:`; handoff, który któryś z nich już ma, ustaw na `szkic`, a to, co się w nim zmieniło, wpisz do `Notatki:`.
   - Nie ma już otwartych kroków realizacyjnych → `Status planu: gotowy do review`.
5. **Skontroluj plan** jak w punkcie 9 procedury; statusu planu ta kontrola nie zmienia. Nie ma otwartych kroków realizacyjnych → wystarczy „Kontrola spójności”.
6. **Zakończ** (także gdy użytkownik rezygnuje z korekty — wtedy najpierw dodaj wg punktu 4 kroki dla znalezisk „poprawić teraz” z ostatniego review): usuń z „Decyzje” dopiski `korekta: trwa`, potem podaj: co się zmieniło, decyzje, wynik kontroli, propozycja commita katalogu planu i polecenie startu: `/relay-run docs/plans/<slug>/<slug>.md` (jest przerwany przebieg w `artifacts/run.md`) albo `Nowa sesja: /relay-step docs/plans/<slug>/<slug>.STEP{N}.md`; gdy następny wpis to `P*` albo `R` — `/relay-review docs/plans/<slug>/<slug>.md`.
