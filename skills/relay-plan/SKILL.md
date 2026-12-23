---
name: relay-plan
description: Planuje zmianę, która nie zmieści się w jednej sesji agenta - analizuje kod i tworzy w docs/plans/{slug}/ plan {slug}.md z pierwszym handoffem dla sztafety (relay) świeżych sesji zakończonej niezależnym review. Tryb lekki - plan, realizacja i niezależny review ryzykownej zmiany w jednej sesji. Wznawia przerwane planowanie, przepisuje istniejący plan i koryguje plan w toku. Frazy - "przygotuj plan z handoffami", "rozpisz na kroki dla kolejnych agentów", "zaplanuj to etapami", "zrób z tego relay", "dokończ planowanie X", "skoryguj plan X", "relay-plan". Nie używaj dla drobnych zmian.
---

# relay-plan — plan i handoffy dla sztafety świeżych sesji

Najpierw załaduj skill `relay-contract` — układ katalogu, statusy, stan repozytorium, stopka, kotwice i szablony są tam.

Wybierz najtańszy sposób, który wystarczy; ostatecznie zdecydujesz po analizie kodu (punkt 7):

- **Bez relay** — drobna zmiana: jeden cel, wynik widać od razu w testach. Powiedz to jednym zdaniem i zrób, o co użytkownik prosi.
- **Tryb lekki** — mieści się w jednej sesji, ale zmienia zachowanie, ma warunki do zachowania albo użytkownik chce planu i niezależnego review. Procedura z różnicami z sekcji „Tryb lekki”.
- **Tryb pełny** — nie mieści się w jednej sesji.

Repozytorium ma własny, pełny proces dla nowych funkcji (specyfikacja → zadania → implementacja) → użyj go zamiast relay.

**Nie zmieniaj kodu produkcyjnego**, dopóki plan nie jest `w toku`. Eksperyment potrzebny do analizy — tylko lokalnie; odwróć go zaraz po sprawdzeniu.

## Procedura

1. **Sprawdź, co już jest.** `ls docs/plans/`, potem:
   - plan tej zmiany ma `Status planu: szkic` → `references/resume.md` (w katalogu tego skilla),
   - prośba o korektę planu z innym statusem → `references/correction.md` (tamże),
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
   - „Kolejność prac” — krok stoi po tych, od których zależy; w tych granicach najpierw kroki usuwające niepewność (rozpoznanie, brakujący stan wyjściowy), potem w kolejności rosnącego ryzyka. Każdy krok ma jeden sprawdzalny rezultat, sam spełnia kryterium ukończenia i mieści się w jednej sesji. Podział i `Notatki:` — „Podział na kroki” niżej,
   - review pośrednie `P*` — gdy kroków realizacyjnych jest więcej niż 5: po ryzykownym kroku i po etapie, orientacyjnie co 3–4 kroki, nie tuż przed `R`. We wpisie podaj zakres kroków i cele, które po nich da się sprawdzić, a scenariusze tylko wtedy, gdy opierają się na nich dalsze kroki. Ostatni wpis to `R`.

   **Podział na kroki.** Kroków ma być jak najmniej: każdy to ponowne wczytanie planu i kodu, nowy handoff i osobna weryfikacja. Osobny krok uzasadnia tylko:
   - wynik, od którego zależy kształt dalszych prac (rozpoznanie, pomiar, prototyp),
   - część, którą trzeba sprawdzić albo móc wycofać osobno (migracja danych, kontrakt publiczny, przełączenie na nową ścieżkę),
   - rozmiar: całość nie zmieści się w jednej sesji, orientacyjnie ponad 30 zmienianych plików; przy jednakowej, mechanicznej zmianie więcej.

   Podział według warstw, modułów albo „kod, potem testy” nie jest powodem. Wychodzi jeden krok → `Tryb: lekki`, inaczej `Tryb: pełny`.

   **`Notatki:`** — krok 2 i dalsze nie dostają teraz handoffu, więc zapisz w ich wpisach wiedzę z analizy, której kolejne sesje nie będą miały: kotwice, wartości, pułapki i warunki dotyczące tylko tego kroku. Nie powtarzaj innych sekcji planu.

   Wychodzi więcej niż ok. 10 kroków realizacyjnych → zaproponuj osobne plany, po jednym na etap. Pierwszy doprowadź do końca procedury; kolejne zostaw jako plany `szkic` z Celami, ustaleniami z analizy i linkiem „Poprzedni plan” — dokończysz je wznowieniem po zamknięciu poprzedniego etapu.

   Artefakty z analizy (np. pomiary) zapisuj w `artifacts/` bez sufiksu.

8. **Napisz handoff kroku 1**: `<slug>.STEP1.md` w katalogu planu wg `references/handoff-template.md` (w `relay-contract`), kompletny, `Handoff: gotowy`, ze „Stanem repozytorium” i stopką 1:1. Handoff każdego następnego kroku napisze krok poprzedni, gdy pozna faktyczny stan kodu.

9. **Skontroluj plan.**
   1. Uruchom „Kontrolę spójności” i popraw błędy.
   2. Uruchom agenta `relay-plan-reviewer`; prompt zawiera wyłącznie ścieżkę planu. Poczekaj na wynik i zapisz go bez zmian w `review/plan_check.md` (zastępuje poprzedni).
   3. Popraw braki w planie i handoffie, a pod wynikiem w `plan_check.md` dopisz linię `Poprawione: K1, K2…`. Brak wymaga decyzji użytkownika → zapytaj.
   4. Były blokujące → po poprawkach uruchom agenta drugi i ostatni raz. Blokujące, których nadal nie umiesz usunąć → pokaż użytkownikowi i zapytaj; do odpowiedzi nie przechodź dalej.

10. **Otwórz plan do realizacji.** Plan ma scenariusze → pokaż je (numer, zachowanie, oczekiwany wynik, wykonawca z powodem) razem z linią `Aplikacja:` i zapytaj o zgodę; po poprawkach zapytaj ponownie. Zgodę zapisz w „Decyzje” (`scenariusze S1–S4 zatwierdzone`); bez niej plan zostaje `szkic`. Potem ustaw `Status planu: w toku` i uruchom „Kontrolę spójności” jeszcze raz. `git status --short -uall` ma wyglądać jak w punkcie 2 (poza katalogiem planu).

11. **Zakończ streszczeniem dla użytkownika:** główne ustalenia, stan wyjściowy, scenariusze albo powód ich braku, kolejność kroków, decyzje, wynik kontroli planu, otwarte pytania wymagające jego decyzji, propozycja commita katalogu planu (kontrakt: „Gałąź i commit”) i polecenia startu do wyboru:
    - krok po kroku: `Nowa sesja: /relay-step docs/plans/<slug>/<slug>.STEP1.md`
    - całość z jednej sesji: `/relay-run docs/plans/<slug>/<slug>.md`

## Tryb lekki

Jedna sesja planuje, realizuje i zleca review; recenzent i tak startuje ze świeżym kontekstem. Różnice w procedurze:

- **Punkt 7:** `Tryb: lekki`, w „Kolejność prac” krok 1 i `R`, bez `P*`.
- **Punkt 9:** tylko „Kontrola spójności”. `relay-plan-reviewer` sprawdza, czy obca sesja zacznie krok bez dodatkowej wiedzy, a tu zaczyna go ta sama.
- **Punkty 10–11:** jednym pytaniem poproś o zgodę na scenariusze i o decyzję: realizować od razu w tej sesji (rekomendowane) czy później.
  - Od razu → plan `w toku`, załaduj `relay-step` i zrealizuj krok 1 (jego punkt 2 pomiń: plan i handoff masz w kontekście), potem `relay-review` dla `R`. O commit zapytaj raz, na końcu review.
  - Później → plan zacznie obca sesja: wykonaj punkt 9 w całości, potem 10 i 11.
