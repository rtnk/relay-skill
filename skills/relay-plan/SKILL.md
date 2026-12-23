---
name: relay-plan
description: Planuje wieloetapową zmianę, która nie zmieści się w jednej sesji agenta - analizuje kod i tworzy w docs/plans/{slug}/ plan {slug}.md z handoffami {slug}.STEP{N}.md dla sztafety (relay) świeżych sesji zakończonej niezależnym review. Wznawia przerwane planowanie, dopisuje handoffy do istniejącego planu i koryguje plan w toku. Frazy - "przygotuj plan z handoffami", "rozpisz na kroki dla kolejnych agentów", "zaplanuj to etapami", "zrób z tego relay", "dokończ planowanie X", "skoryguj plan X", "relay-plan". Nie używaj dla zmian mieszczących się w jednej sesji.
---

# relay-plan — plan i handoffy dla sztafety świeżych sesji

Najpierw załaduj skill `relay-contract` — układ katalogu, statusy, stan repozytorium, stopka, kotwice i szablony są tam.

Dla zmian, które nie mieszczą się w jednym kontekście agenta. Jeśli repozytorium ma własny, pełny proces dla nowych funkcji (specyfikacja → zadania → implementacja), użyj go; ten łańcuch jest dla zmian, które takiego procesu nie potrzebują. Użytkownik zleca plan małej zmiany → powiedz jednym zdaniem, że zmieści się w jednej sesji, i zrób, o co prosi.

**Nie zmieniaj kodu produkcyjnego.** Eksperyment potrzebny do analizy — tylko lokalnie; odwróć go zaraz po sprawdzeniu.

## Procedura

1. **Sprawdź, co już jest.** `ls docs/plans/`, potem:
   - plan tej zmiany ma `Status planu: szkic` → „Wznowienie planowania”,
   - prośba o korektę planu z innym statusem → „Korekta planu w toku”,
   - istniejący plan bez handoffów → przepisz go do układu i sekcji szablonu ze `Status planu: szkic`, uzupełnij braki (w tym nagłówek z punktu 2 i stan wyjściowy z punktu 4) i przejdź do punktu 8, bez ponownej pełnej analizy,
   - inny plan o tym obszarze → przeczytaj jego „Podsumowanie” i „Poza zakresem” i podlinkuj go jako „Poprzedni plan”; jest `w toku` → zapytaj, czy rozszerzyć go korektą.

2. **Ustal stan repozytorium.** Przeczytaj konwencje repozytorium. Ustal gałąź roboczą i docelową (`git symbolic-ref --short refs/remotes/origin/HEAD`; błąd → `origin/main`, `main` albo wg konwencji), `Bazowy SHA` = `git rev-parse --short HEAD` i `git status --short -uall`. Odpowiedzi użytkownika z tego punktu zapisz w „Decyzje”, gdy tylko powstanie plan.
   - Bieżąca gałąź jest docelowa → zaproponuj nową wg „Gałąź i commit” (`<slug>` ustal już teraz); po zgodzie utwórz ją przed założeniem plików planu.
   - Niezacommitowane zmiany → zapytaj, czy plan ma je obejmować. Nie → niech użytkownik je zacommituje albo odłoży, zanim ustalisz `Bazowy SHA`. Tak → w punkcie 8 wymień je w STEP1 z poleceniem, żeby krok 1 doliczył je do `Pliki kroku:`.

3. **Ustal cel i załóż plan.** Wypisz: co ma się zmienić, co ma zostać bez zmian (zachowanie, kontrakty publiczne, format danych, kompatybilność, konfiguracja…), jakie są ograniczenia. Cele formułuj tak, żeby dało się je sprawdzić.

   Od razu utwórz `mkdir -p docs/plans/<slug>/artifacts docs/plans/<slug>/review` i `docs/plans/<slug>/<slug>.md` — cały szablon `references/plan-template.md` (w `relay-contract`) z wypełnionym nagłówkiem (`Status planu: szkic`) i Celami. Sekcje bez treści zostaw z polami `<…>`: po nich wznowienie pozna, co zostało. Od tej chwili ustalenia, pytania i odpowiedzi zapisuj w planie na bieżąco.

4. **Zmierz stan wyjściowy.** Uruchom build, testy i linter (jeśli repozytorium go konfiguruje) na `Bazowy SHA`; zapisz `artifacts/baseline.md` wg „Stan wyjściowy i kryterium ukończenia”, a komendy, pułapki i linię `Stan wyjściowy:` w „Środowisko i pułapki”. Długi przebieg puść w tle i analizuj dalej.
   - Niezacommitowane zmiany poza katalogiem planu → mierz w tymczasowym `git worktree` na `Bazowy SHA` i usuń go po pomiarze; tam się nie buduje → na bieżącym drzewie, z listą tych zmian w `baseline.md`.
   - Czerwone testy → wypisz każdą porażkę z nazwy. Porażka w obszarze zmiany → w punkcie 6 zapytaj, czy naprawa wchodzi do planu (cel i krok), czy do „Poza zakresem”. Czerwony test nie może być metodą weryfikacji celu, dopóki żaden krok go nie naprawia.
   - Build nie przechodzi → w punkcie 6 zapytaj: naprawa jako krok 1, który uzupełnia też `baseline.md` o wyniki testów (rekomendowane), czy po stronie użytkownika — wtedy plan zostaje `szkic`, a po naprawie wznów planowanie.
   - Nie da się uruchomić → linia `Stan wyjściowy: nieustalony — {powód}, ustala krok 1`, bez linku do `baseline.md`; krok 1 ustala stan wyjściowy przed pierwszą zmianą, zapisuje plik i dodaje link.
   - **Aplikacja**, którą da się uruchomić → uruchom ją raz, wykonaj w niej jedno działanie i zapisz linię `Aplikacja:` w „Środowisko i pułapki”: świeża sesja ma ją wystartować, sterować nią i posprzątać bez pytania, zawsze na własnej instancji: port wybierany z wolnych, tymczasowa baza i katalogi. Repozytorium ma już taki opis (README, Makefile, skill projektu) → odsyłacz zamiast kopii. Sekret → nazwa zmiennej i skąd ją wziąć, bez wartości. Nie da się uruchomić albo brakuje dostępu → w punkcie 6 zapytaj: użytkownik daje dostęp, krok przygotowania środowiska czy scenariusze po jego stronie. Powstanie dopiero w planie → `ustala krok N`, także w jego handoffie. Nie ma czego uruchomić → `brak — powód`.
   - Uruchomienie zmieniło drzewo (porównaj `git status --short -uall` sprzed i po) → usuń nowe pliki, a śledzone przywróć tylko wtedy, gdy przedtem nie miały niezacommitowanych zmian; opisz to w „Środowisko i pułapki”.

5. **Przeanalizuj kod — nie zgaduj.** Obszarów jest więcej niż jeden → zacznij od linii `Do rozpoznania: …` z listą obszarów w „Jak to działa teraz”. Po każdym obszarze dopisz ustalenia do „Jak to działa teraz” i „Problemy” i wykreśl go z listy; pustą linię usuń. W każdym obszarze sprawdź:
   - pliki objęte zmianą i ścieżki wywołań (LSP: `findReferences`, `incomingCalls`; bez LSP — wyszukiwanie tekstowe),
   - testy, konfiguracja, rejestracje zależności, skrypty buildu,
   - miejsca odwołujące się po nazwie lub tekście (refleksja, serializacja, klucze konfiguracji, szablony, skrypty),
   - historia kluczowych plików (`git log --oneline -- <plik>`).

   Szukaj realnych kosztów i ryzyk, rozbieżności (dwa miejsca opisujące to samo inaczej) i ukrytych zależności. Każde twierdzenie w planie ma kotwicę albo oznaczenie „do potwierdzenia w kroku N”.

   Duży kod → rozpoznanie możesz zlecić subagentom tylko do odczytu (np. `Explore`), jeden obszar na agenta, wynik z kotwicami; twierdzenia, na których opiera się plan, sprawdź w kodzie sam.

6. **Bramka: pytania.** Zapisz pytania w „Otwarte pytania” (`Q1`, `Q2`…) z założeniem obowiązującym do czasu odpowiedzi. Zadaj teraz i poczekaj na odpowiedź, gdy od pytania zależy zakres, krok 1 albo — w dalszych krokach — zachowanie, kontrakt lub istniejące testy, a odpowiedź nie wymaga wyniku wcześniejszego kroku; odpowiedzi zapisz wg „Decyzje i pytania”.

7. **Uzupełnij plan:**
   - diagnoza przed rozwiązaniem — „Jak to działa teraz”, „Problemy” z konkretami,
   - każda istotna alternatywa → wpis w „Decyzje” z jednym zdaniem uzasadnienia i odrzuconą opcją,
   - „Weryfikacja” — jak sprawdzimy każdy cel; wartości z pomiaru (z warunkami) albo z pokazanego wyliczenia; brak wartości wyjściowej → pierwszy krok ją ustala,
   - „Co musi zostać zachowane” z metodą sprawdzenia,
   - „Scenariusze” — dla celu widocznego z zewnątrz i dla warunku do zachowania, którego nie pilnuje test; w tabeli zostaje samo `S<n>`. Całe zachowanie, a nie warianty, które sprawdzają testy: zwykle 1–3, najwyżej ok. 8. Konkretne konta, dane i jednoznaczny wynik; wykonawca wg kontraktu. Scenariusz warunku do zachowania przejdź od razu — tak poznasz stan wyjściowy. Biblioteka ze zmianą publicznego API → mały skrypt, który jej używa. Nie ma czego uruchomić → `(brak) — powód`,
   - „Środowisko i pułapki” — komendy buildu i testów, znane pułapki z obejściami,
   - „Poza zakresem” — co świadomie pomijamy i dlaczego,
   - „Kolejność prac” — krok stoi po tych, od których zależy; w tych granicach najpierw kroki usuwające niepewność (rozpoznanie, brakujący stan wyjściowy), potem w kolejności rosnącego ryzyka. Każdy krok sam spełnia kryterium ukończenia i mieści się w jednej sesji: jeden sprawdzalny rezultat, orientacyjnie do 10–15 zmienianych plików,
   - review pośrednie `P*` — gdy kroków realizacyjnych jest więcej niż 5: po ryzykownym kroku i po etapie, orientacyjnie co 3–4 kroki, nie tuż przed `R`. We wpisie podaj zakres kroków i cele, które po nich da się sprawdzić, a scenariusze tylko wtedy, gdy opierają się na nich dalsze kroki. Ostatni wpis to `R`.

   Wychodzi więcej niż ok. 10 kroków realizacyjnych → zaproponuj osobne plany, po jednym na etap. Pierwszy doprowadź do końca procedury; kolejne zostaw jako plany `szkic` z Celami, ustaleniami z analizy i linkiem „Poprzedni plan” — dokończysz je wznowieniem po zamknięciu poprzedniego etapu.

   Artefakty z analizy (np. pomiary) zapisuj w `artifacts/` bez sufiksu.

8. **Napisz handoffy** w katalogu planu wg `references/handoff-template.md`:
   - `<slug>.STEP1.md` — kompletny, `Handoff: gotowy`, ze „Stanem repozytorium”,
   - `<slug>.STEP2..N.md` — szkice (`Handoff: szkic`) z sekcjami, których szablon wymaga od szkicu. Zapisz tu wiedzę z analizy — kolejne sesje jej nie będą miały,
   - w każdym stopka 1:1 z szablonu.

9. **Skontroluj plan.**
   1. Uruchom „Kontrolę spójności” i popraw błędy.
   2. Uruchom agenta `relay-plan-reviewer`; prompt zawiera wyłącznie ścieżkę planu. Poczekaj na wynik i zapisz go bez zmian w `review/plan_check.md` (zastępuje poprzedni).
   3. Popraw braki w planie i handoffach, a pod wynikiem w `plan_check.md` dopisz linię `Poprawione: K1, K2…`. Brak wymaga decyzji użytkownika → zapytaj.
   4. Były blokujące → po poprawkach uruchom agenta drugi i ostatni raz. Blokujące, których nadal nie umiesz usunąć → pokaż użytkownikowi i zapytaj; do odpowiedzi nie przechodź dalej.

10. **Otwórz plan do realizacji.** Plan ma scenariusze → pokaż je (numer, zachowanie, oczekiwany wynik, wykonawca z powodem) razem z linią `Aplikacja:` i zapytaj o zgodę; po poprawkach zapytaj ponownie. Zgodę zapisz w „Decyzje” (`scenariusze S1–S4 zatwierdzone`); bez niej plan zostaje `szkic`. Potem ustaw `Status planu: w toku` i uruchom „Kontrolę spójności” jeszcze raz. `git status --short -uall` ma wyglądać jak w punkcie 2 (poza katalogiem planu).

11. **Zakończ streszczeniem dla użytkownika:** główne ustalenia, stan wyjściowy, scenariusze albo powód ich braku, kolejność kroków, decyzje, wynik kontroli planu, otwarte pytania wymagające jego decyzji, propozycja commita katalogu planu (kontrakt: „Gałąź i commit”) i polecenia startu do wyboru:
    - krok po kroku: `Nowa sesja: /relay-step docs/plans/<slug>/<slug>.STEP1.md`
    - całość z jednej sesji: `/relay-run docs/plans/<slug>/<slug>.md`

## Wznowienie planowania

Plan ma `Status planu: szkic`, więc żaden krok nie jest rozpoczęty.

1. Przeczytaj plan, istniejące handoffy, `artifacts/` i `review/plan_check.md`. Zapisanych ustaleń nie analizuj od nowa.
2. Sprawdź stan repozytorium:
   - bieżąca gałąź inna niż `Gałąź robocza` → zapytaj, na której planować,
   - `git diff --name-only <Bazowy SHA> HEAD -- . ':!docs/plans'` zwraca pliki albo błąd → ustaw `Bazowy SHA` na bieżący HEAD, sprawdź ponownie kotwice w tych plikach, powtórz stan wyjściowy i odśwież „Stan repozytorium” w STEP1, jeśli już jest. Wyjątek: te commity to zmiany, które plan ma obejmować → baza zostaje,
   - niezacommitowane zmiany, o których plan nie mówi → jak w punkcie 2 procedury.
3. Kontynuuj procedurę od pierwszego punktu bez kompletnego wyniku:

   | Czego brakuje | Punkt |
   |---|---|
   | linia `Stan wyjściowy:` albo `Aplikacja:` niewypełniona | 4 |
   | linia `Do rozpoznania:` albo pola `<…>` w „Jak to działa teraz” lub „Problemy” | 5 |
   | odpowiedź na pytanie, na które punkt 6 każe poczekać | 6 |
   | pola `<…>` w pozostałych sekcjach planu | 7 |
   | handoff wpisu z „Kolejność prac” albo jego wymagane sekcje | 8 |
   | nic; jest `review/plan_check.md` → zacznij od braków spoza linii `Poprawione:` | 9 |
   | zgoda na scenariusze w „Decyzje” | 10 |

## Korekta planu w toku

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
   - Nowy krok → numer albo litera wg „Kolejność prac” i handoff-szkic. Zmiana kolejności → przestaw wpisy, numery zostają. Anulowany → wg „Pominięcie kroku”, plik handoffu zostaje.
   - Krok `[~]`, który zostaje → popraw jego handoff poza „Stanem repozytorium”, a w „Przebieg” dopisz `korekta planu: D<n>` i co dalej z częściowymi zmianami. Inny krok ma być przed nim → cofnij go na `[ ]`.
   - Wycofanie częściowych zmian wpisz z potwierdzoną listą plików jako pierwszy punkt „Kroki” najbliższego otwartego kroku (nie ma żadnego → dodaj krok), z zasadą „Wycofanie zmian” z kontraktu; korekta nie zmienia kodu.
   - Dostosuj sekcje planu, których dotyczy decyzja, kolumnę „Krok” w „Problemy”, otwarte pytania, scenariusze (usunięty znika z planu, a jego numer zostaje w decyzji; nowy dostaje kolejny; plan bez linii `Aplikacja:` → punkt 4 procedury) oraz zakres i cele otwartych `P*`; `P*`, po którym nie ma już kroków, anuluj. `Bazowy SHA` i stan wyjściowy zostają.
   - Handoff najbliższego otwartego kroku: wszystkie sekcje, bieżący „Stan repozytorium” (poza krokiem `[~]`), `gotowy`. Handoffy dalszych kroków zaktualizuj i ustaw na `szkic`.
   - Nie ma już otwartych kroków realizacyjnych → `Status planu: gotowy do review`.
5. **Skontroluj plan** jak w punkcie 9 procedury; statusu planu ta kontrola nie zmienia. Nie ma otwartych kroków realizacyjnych → wystarczy „Kontrola spójności”.
6. **Zakończ** (także gdy użytkownik rezygnuje z korekty — wtedy najpierw dodaj wg punktu 4 kroki dla znalezisk „poprawić teraz” z ostatniego review): usuń z „Decyzje” dopiski `korekta: trwa`, potem podaj: co się zmieniło, decyzje, wynik kontroli, propozycja commita katalogu planu i polecenie startu: `/relay-run docs/plans/<slug>/<slug>.md` (jest przerwany przebieg w `artifacts/run.md`) albo `Nowa sesja: /relay-step docs/plans/<slug>/<slug>.STEP{N}.md`; gdy następny wpis to `P*` albo `R` — `/relay-review docs/plans/<slug>/<slug>.md`.
