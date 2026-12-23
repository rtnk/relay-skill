---
name: relay-step
description: Realizuje jeden krok sztafety relay (plik docs/plans/{slug}/{slug}.STEP{N}.md) w świeżej sesji - sprawdza świeżość handoffu, wykonuje i weryfikuje zakres kroku, na koniec aktualizuje plan nadrzędny i handoff kolejnego kroku albo oznacza plan jako gotowy do review. Frazy - "zrealizuj STEP3", "zrealizuj krok N planu X", "kontynuuj plan X", "następny krok planu X", "kolejny krok relay", "relay-step", albo ścieżka docs/plans/*/*.STEP*.md.
---

# relay-step — realizacja jednego kroku

Najpierw załaduj skill `relay-contract` — statusy, „Kolejność prac”, „Stan repozytorium”, „Decyzje i pytania”, „Zamykanie kroku”, szablon handoffu.

Katalog planu to `docs/plans/<slug>/`; handoffy, `artifacts/…` i `review/…` są względem niego.

Uruchomiony przez orkiestrator `relay-run` (agent `relay-runner`, prompt mówi „tryb subagenta”) → stosuj sekcję „Tryb subagenta” na końcu; ma pierwszeństwo przed każdym „zapytaj” i „zatrzymaj się” oraz przed punktem 7.

## 1. Ustal krok

Zacznij od nagłówka planu i „Kolejność prac”, także gdy podano ścieżkę handoffu.

- `Status planu: szkic` → zatrzymaj się i odeślij do `relay-plan`. `zakończony` → powiedz to i zakończ.
- **Podany plan, katalog planu albo „kontynuuj plan X”** → następny wpis wg kontraktu. Gdy `artifacts/run.md` ma `Stan przebiegu: trwa` albo `przerwany`, zadaj najpierw jedno pytanie: wznowić `/relay-run` czy zrobić tylko ten wpis.
- **Podany krok** (ścieżka `<slug>.STEP{N}.md` albo numer) → ten krok, jeśli jest następnym wpisem. Jeśli nie jest:
  - jest zamknięty → nie realizuj go drugi raz; powiedz to i zaproponuj następny wpis,
  - przed nim jest otwarty wpis → zatrzymaj się i zaproponuj zacząć od tamtego.
- Następny wpis to `P*` albo `R` → przekaż do skilla `relay-review`.
- Użytkownik chce pominąć krok → „Pominięcie kroku” w kontrakcie, potem polecenie startu następnego wpisu (punkt 7).
- Niejasne → jedno pytanie.

## 2. Przeczytaj

Handoff w całości. Z planu (`<slug>.md`): Cele, Co musi zostać zachowane, Decyzje, Otwarte pytania, Weryfikacja, Środowisko i pułapki, Zmiany tymczasowe, Kolejność prac, Poza zakresem oraz sekcje wskazane w handoffie. Poprzednie handoffy tylko w razie potrzeby. Załaduj skille wskazane w handoffie.

## 3. Sprawdź gotowość i świeżość

W tej kolejności, zanim zmienisz cokolwiek w kodzie:

1. **Bazowy SHA** — procedura z „Stan repozytorium”; plan bez pola `docelowa` → pomiń.
2. **Handoff.** STEP1 jest szkicem → zatrzymaj się i odeślij do `relay-plan`. Wykonaj „Uzupełnienie handoffu” (niżej) zamiast punktu 3, gdy:
   - handoff innego kroku to `szkic`, albo
   - jest `gotowy`, ale nieaktualny: między krokiem K z jego nagłówka „Stan po kroku K” a tym krokiem jest zamknięty krok z gotowym handoffem (np. `3b` wykonano, `3c` pominięto, a tu stoi „Stan po kroku 3”).
3. **Rozjazd** — porównaj „Stan repozytorium” handoffu z bieżącym i odczytaj kotwice z „Pliki i symbole”. Rozjazd → opisz go i zapytaj; zaakceptowane różnice zapisz w „Przebieg”.
4. **Wznowienie** — krok ma `[~]` albo opis prac w „Przebieg”: ustal z `git status --short -uall` i `git diff <HEAD z handoffu>`, co z „Przebiegu” faktycznie jest w kodzie, i kontynuuj od pierwszej niezrobionej rzeczy. „Przebieg” ma już `Pliki kroku:` → krok był zamykany: nie realizuj go od nowa. Zrób tylko to, czego żądają późniejsze wpisy (niezgodność z kontroli, decyzja), potem przejdź punkty 5–6 od początku: istniejące zapisy popraw zamiast dublować, brakujące dokończ.
5. **Otwarte pytania** planu bez dopisku `→ D…`, które dotyczą kroku → „Decyzje i pytania”; zadaj je jednym zestawem.

### Uzupełnienie handoffu

1. Znajdź ostatni gotowy handoff: najbliższy wcześniejszy w „Kolejność prac” z `Handoff: gotowy`. Każdy plik z zestawu plików od jego HEAD musi być na jego liście `Zmienione od HEAD:` albo w jego „Przebieg” — jako `Pliki kroku:`, `Pliki spoza kroku:` lub zaakceptowany przez użytkownika. Inny plik, inna gałąź niż w planie albo nieistniejący HEAD → rozjazd, z wyjątkami z kontraktu.
2. Wypełnij wszystkie sekcje szablonu z „Przebiegu” i not poprzednich kroków, planu i kodu; „Stan repozytorium” — bieżący, nagłówek „Stan po kroku K” — ostatni zamknięty krok, kotwice — odczytane z kodu. Cel zostaje; kotwica, której nie da się odnaleźć → rozjazd.
3. Ustaw `Handoff: gotowy`, dopisz w „Przebieg” „handoff uzupełniony przez sesję kroku N”, załaduj wskazane skille i pracuj dalej od punktu 4.

## 4. Realizuj tylko zakres kroku

- Oznacz krok w planie `[~]`, a po jego tytule wpisz `W toku <date +%F>.`
- Linia `Stan wyjściowy:` w planie mówi „nieustalony” → przed pierwszą zmianą w kodzie uruchom build, testy i linter, zapisz `artifacts/baseline.md` i popraw tę linię (z linkiem do pliku).
- Rzeczy z „Poza zakresem” — nie ruszać. Refaktoryzacje „przy okazji” — nie.
- Po każdej istotnej zmianie dopisz wpis do „Przebieg”: co, gdzie (kotwica), odchylenie od planu, problem i obejście. To pamięć kroku — przetrwa kompaktowanie kontekstu i przerwanie sesji.
- **Bramka:** zmiana zachowania, kontraktu publicznego albo istniejących testów (modyfikacja lub usunięcie asercji czy przypadków) → najpierw decyzja użytkownika i wpis w „Decyzje”. Dodanie nowych testów nie wymaga zgody.
- **Korekta planu:** trzeba zmienić Cele, granice, istniejącą decyzję albo dodać, usunąć, przestawić lub zmienić cel kolejnych kroków → zapytaj przed zamknięciem kroku, z opcją „korekta planu”. Wybrana → zapisz to w „Decyzje” z `korekta: trwa`, zamknij krok, jeśli jego zakres jest zrobiony (inaczej zostaw `[~]` ze stanem pracy w „Przebieg”), zaproponuj commit jak w punkcie 7 (krok został `[~]` → tylko katalog planu, bez wpisywania `Pliki kroku:`) i zakończ poleceniem `Nowa sesja: /relay-plan korekta docs/plans/<slug>/<slug>.md — <powód>`.
- Kod dodany tylko na czas prac (diagnostyka, flagi, stuby) → wpis w „Zmiany tymczasowe” planu.
- **Krok za duży na jedną sesję** albo do podziału wg „Decyzje”: zatrzymaj się w spójnym stanie (kryterium ukończenia spełnione), zawęź wpis kroku w planie do zrobionej części i napisz w „Przebieg”, co przechodzi dalej. Resztę wstaw bezpośrednio po nim jako krok z kolejną literą wg „Kolejność prac” i własnym handoffem (np. `<slug>.STEP3b.md`). Potem zamknij krok wg punktów 5–6 — następnym krokiem jest ten nowy.

## 5. Weryfikuj uruchomieniem, nie deklaracją

Build, testy i sprawdzenia z „Weryfikacja” handoffu — metodą z planu; wynik porównaj ze stanem wyjściowym (`artifacts/baseline.md`) wg „Stan wyjściowy i kryterium ukończenia”. Artefakty zapisuj w `artifacts/` z sufiksem `_step{N}`. Wyniki, także porażki, zapisz w „Przebieg”.

- Uruchamiasz aplikację → własna instancja na wolnym porcie i tymczasowych danych. Zanim coś do niej wyślesz, potwierdź, że na porcie nasłuchuje twój proces; cudzego nie używaj i nie zatrzymuj.
- Kryterium niespełnione → krok nie dostaje `[x]`. Nie da się tego naprawić w zakresie kroku → zapytaj.
- Sprawdzenie wymaga człowieka, ale obejmuje je scenariusz użytkownika, a dalsza praca nie zależy od wyniku → nie czekaj; w „Przebieg” i nocie wpisz `do sprawdzenia w S<n>`.
- Inne sprawdzenie wymaga człowieka (urządzenie, dostęp, ocena) → napisz, co zrobić i jaki wynik podać, i poczekaj na wynik.
- Czego nie da się zweryfikować — napisz wprost dlaczego.

## 6. Zamknij krok

Wykonaj „Zamykanie kroku” z kontraktu punkt po punkcie. Przy tym:

- **`Pliki kroku:`** — dolicz pliki z `git status --short -uall`, które krok przywrócił do stanu z HEAD handoffu (np. usunięty kod tymczasowy po commicie poprzedniego kroku); nie ma ich w zestawie plików.
- **Opisy i szkice kolejnych kroków** — popraw kotwice, wartości i szczegóły, które krok zmienił; w ramach ich celu.
- **Handoff następnego otwartego kroku realizacyjnego:**
  - `szkic` → wypełnij wszystkie sekcje szablonu: „Stan po kroku N” z „Przebiegu”, „Warunki konieczne” z planu, „Kroki”, „Skille do załadowania”, poprawione pliki i weryfikacja; ustaw `gotowy`,
  - `gotowy` → podmień „Stan repozytorium” i „Stan po kroku N” (z numerem tego kroku), popraw kotwice, wartości, warunki i kroki, których dotknęły zmiany,
  - nie ma pliku → napisz go wg szablonu.
- **Nota przy `[x]`:** `Wykonany <date +%F>`, link do handoffu, zmiany, odchylenia, skorygowane wartości, decyzje, artefakty (`artifacts/*_step{N}.*`).

## 7. Zakończ

Krótko dla użytkownika: co zrobiono, wyniki weryfikacji, odchylenia, `Pliki spoza kroku:`, sprawy do decyzji oraz:

- **Commit** wg „Gałąź i commit”: propozycja komunikatu (format repozytorium) z pytaniem, czy commitować. Bieżąca gałąź jest docelowa → w tym samym pytaniu zaproponuj nową gałąź; po zgodzie utwórz ją i przed commitem zaktualizuj `Gałąź robocza` w planie i `Gałąź:` w następnym handoffie.
- **Polecenie startu** dla następnego wpisu z „Kolejność prac”: krok M (np. `4` albo `3b`) → `Nowa sesja: /relay-step docs/plans/<slug>/<slug>.STEP{M}.md`; `P*` albo `R` → `Nowa sesja: /relay-review docs/plans/<slug>/<slug>.md`.

## Tryb subagenta

Nie masz kontaktu z użytkownikiem. Orkiestrator przekaże mu twoje pytania, zapisze odpowiedzi w planie i uruchomi świeżą sesję tego samego kroku. Zawsze kończysz blokiem „Wynik kroku” z kontraktu; pierwsza pasująca reguła:

- **Krok z promptu jest już `[x]`** (poprzednia sesja nie oddała wyniku) → nic nie zmieniaj; odtwórz „Wynik kroku” z noty i „Przebiegu”.
- **Krok nie może się zacząć** — plan albo STEP1 to `szkic`, w „Decyzje” jest `korekta: trwa`, krok jest `[-]`, wcześniejszy krok jest otwarty → `BLOKADA`; niczego nie zapisuj i nie oznaczaj kroku `[~]`.
- **Przed krokiem jest otwarty `P*` albo następny wpis to `R`** → `REVIEW`; nie ładuj `relay-review`.
- **Rozjazd**, także przy uzupełnianiu handoffu → zawsze `BLOKADA`, nawet gdy widzisz rozsądne opcje.
- **Potrzebne działanie użytkownika** — weryfikacja przez człowieka (poza sprawdzeniem odłożonym do scenariusza, punkt 5), urządzenie, dostęp, czerwony build albo testy bez rozwiązania w zakresie kroku → `BLOKADA`.
- **Każde inne „zapytaj”** (baza, bramka, korekta planu) → `PYTANIE`. Nie wybieraj opcji za użytkownika i nie zgaduj odpowiedzi. Otwarte pytania planu: założenie albo `PYTANIE` wg „Decyzje i pytania”.
- **Krok za duży** → po zamknięciu zawężonego kroku status `CZĘŚCIOWY`.
- **Krok zamknięty** → `WYKONANY`.

Poza tym:

- **Przed `PYTANIE` i `BLOKADA`** (poza krokiem, który nie może się zacząć): krok ma w planie `[~]`, a w „Przebieg” jest wpis z ID (`Q<N>.<n>`, numeracja ciągła w całym kroku): pytanie albo potrzebne działanie, kontekst, opcje ze skutkami, rekomendacja oraz stan pracy — co zrobione, co czeka.
- **Wznowienie po odpowiedzi:** jest w „Decyzje” i w „Przebieg” — przeczytaj obie i kontynuuj od punktu 3.
- Nie pytaj o `run.md`. Punkt 7 zastępuje „Wynik kroku”: bez pytania o commit i gałąź, bez polecenia startu. Nie commituj — komunikat podaj w polu `Commit`.
- Nie uruchamiaj subagentów i nie zaczynaj następnego kroku.
