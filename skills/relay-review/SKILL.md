---
name: relay-review
description: Niezależny review sztafety relay z docs/plans/{slug}/{slug}.md - końcowy, pośredni po kroku albo doraźny. Zleca przejście scenariuszy agentowi relay-verifier i ocenę diffu agentowi relay-reviewer (duży diff kilku naraz), zapisuje raporty w review/, zbiera decyzje użytkownika i dopisuje do planu kroki poprawek albo „Podsumowanie”; wznawia przerwany review, a plan przed startem oddaje do kontroli agentowi relay-plan-reviewer. Frazy - "zrób review planu X", "review po kroku N", "podsumuj plan X", "zamknij plan X", "wznów review", "relay-review", albo plan ze statusem „gotowy do review” lub „w review”.
---

# relay-review — niezależny review i podsumowanie

Najpierw załaduj skill `relay-contract` — „Kolejność prac”, „Stan repozytorium”, „Uruchomienie testów”. Plan ma scenariusze → przeczytaj też jego `references/scenarios.md`.

Ten skill działa w **sesji głównej** — tylko ona rozmawia z użytkownikiem, a review ma bramkę decyzji. Jeśli działasz jako subagent, zatrzymaj się i zwróć: „review wymaga sesji głównej”. Wywołuje go użytkownik albo orkiestrator `relay-run` (sekcja „Wywołanie z relay-run”).

Review ocenia wynik niezależnie od narracji wykonawców: agent dostaje plan i diff, a nie twoje wnioski.

Katalog planu to `docs/plans/<slug>/`; ścieżki niżej są względem niego.

## Wpis i nota review

- **Wpis** `P*` i `R`: `[ ]` → `[~]` (runda trwa albo czeka na decyzje) → `[x]`; po decyzji o poprawkach, korekcie albo kolejnej rundzie wraca do `[ ]`. `P*`, po którym nie ma już kroków → `[-]`. Kroki poprawek wstaw bezpośrednio przed nim; po nich ten sam wpis idzie jako kolejna runda.
- **Numer rundy `K`** jest wspólny dla całego planu: najwyższy numer z `review/review_r*.md` + 1.
- **Nota**, osobna linia na rundę. Na starcie: `Runda K: trwa; drzewo: <odcisk>` (przy podziale dalej `; części: A, B: <ścieżki>…`). Po zapisaniu raportu: `Runda K: [raport](review/review_r{K}.md), [scenariusze](review/scenarios_r{K}.md), drzewo: <odcisk>, werdykt: …, decyzje: oczekują | D7–D9 | brak` — link do scenariuszy, gdy je przechodzono; gdy czeka na użytkownika, na końcu `, scenariusze użytkownika: oczekują`.
- **`HEAD po review:`** w zamykanym `P*`: SHA z pola „Zakres” raportu, `brak — niezacommitowane zmiany` (pliki poza katalogiem planów) albo `brak — obszar bez review`.

## 1. Ustal, co zrobić

Przeczytaj nagłówek planu i „Kolejność prac”. Pierwszy pasujący przypadek:

- `Status planu: szkic` → zatrzymaj się i odeślij do `relay-plan`.
- `Status planu: zakończony` → powiedz to, wskaż „Podsumowanie” i zakończ.
- W „Decyzje” jest `korekta: trwa` → zatrzymaj się wg „Kolejność prac” kontraktu.
- Żaden krok realizacyjny nie jest `[~]`, `[x]` ani `[-]` → „Review planu przed startem”.
- `[~]` ma wpis `P*` albo `R` → `references/resume.md` (w katalogu tego skilla).
- `[~]` ma krok realizacyjny → review dopiero po jego zamknięciu; podaj polecenie `/relay-step` dla tego kroku i zakończ.
- Pierwszy `[ ]` to `P*` albo `R` → runda dla tego wpisu, punkt 2.
- Pierwszy `[ ]` to krok realizacyjny:
  - prośba o review → **runda doraźna**: wstaw przed tym krokiem wpis `P{n}` (pierwszy wolny numer, format z szablonu planu), zakres: kroki zamknięte od poprzedniego `P*` i cele, które po nich da się sprawdzić; potem punkt 2,
  - prośba o podsumowanie albo zamknięcie planu → wymień otwarte kroki i zapytaj: review pośredni teraz, pominięcie kroków (kontrakt: „Pominięcie kroku”) czy powrót do realizacji.

## 2. Przygotuj rundę

1. Bieżąca gałąź inna niż `Gałąź robocza` → zapytaj. Sprawdź Bazowy SHA (kontrakt: „Stan repozytorium”), zanim policzysz diff. Baza się przesunęła → uzupełnij `artifacts/baseline.md` wg kontraktu, a porażki, których nie da się ustalić, zapisz tam jako nieustalone; recenzent nie policzy ich wtedy jako nowych.
2. Ustal `SHA od` — początek diffu do czytania. To `HEAD po review` z ostatniego wpisu `P*` `[x]`, jeśli jest w nim SHA i `git merge-base --is-ancestor <Bazowy SHA> <HEAD po review>` kończy się kodem 0; w każdym innym przypadku `Bazowy SHA`.
3. Zmierz diff: `git diff --shortstat <SHA od> -- :/ ':/!docs/plans'` oraz pliki nieśledzone: `git ls-files --others --exclude-standard --full-name -- :/ ':/!docs/plans'`. Orientacyjnie powyżej 1500 zmienionych linii albo 40 plików → podziel go wg `references/split.md`.
4. Policz „Odcisk drzewa”. Potem w jednym zapisie planu: wpis `[~]`, `Status planu: w review`, nota `Runda K: trwa; drzewo: <odcisk>` — przy podziale z listą części, np. `Runda K: trwa; drzewo: 3f2a9c1…; części: A, B: src/api, C: src/ui`.
5. Zachowaj wynik `git status --short -uall` do porównania po review.

### Odcisk drzewa

Skrót treści wszystkich plików poza katalogiem planów, także niezacommitowanych i nieśledzonych; commit tych samych treści go nie zmienia. Zmienna nierozwinięta → podstaw katalog tego skilla.

```bash
bash "${CLAUDE_SKILL_DIR}/../relay-contract/scripts/relay-tree.sh" docs/plans/<slug>
```

**Kod się zmienił**, gdy odcisk różni się od zapisanego w nocie rundy, a `git diff --name-only <z noty> <bieżący>` pokazuje coś poza plikami użytkownika (tylko w `Pliki spoza kroku:` albo zaakceptowane). Diff zwraca błąd (inny klon) → licz to jako zmianę. Nota bez `drzewo:` → zapytaj, czy od review coś zmieniano. Skrypt ostrzega o podmodule (kod 3) → odcisk nie obejmuje zmian w jego środku: nie uznawaj kodu za niezmieniony, tylko pokaż podmoduł i zapytaj.

## 3. Zleć scenariusze i review

Po kolei: najpierw scenariusze, potem recenzent, który korzysta z ich wyników. Nieudany scenariusz nie wstrzymuje review — wszystko trafia do jednej bramki.

### Scenariusze

Pomiń, gdy plan ma w „Scenariusze” `(brak)` albo wpis `P*` nie ma pola `scenariusze:`. Starszy plan bez tej podsekcji → przy `R` zapytaj raz: dopisać je korektą planu czy zamknąć bez nich (decyzja do „Decyzje”).

Agent `relay-verifier`; prompt zawiera wyłącznie:

```
Plan: docs/plans/<slug>/<slug>.md
Runda: <K>
Drzewo: <odcisk>
Scenariusze: <agenta: w R wszystkie, w P* z wpisu | brak>[; potem: <tylko w kolejnej rundzie R>]
Użytkownika: <w R wszystkie | brak>
```

Kolejna runda tego samego wpisu nie przechodzi od razu wszystkich scenariuszy — podział wg `references/fix-round.md`, „Scenariusze w kolejnej rundzie”.

W raporcie brakuje wiersza zleconego scenariusza (poza `potem:` pominiętym z powodu porażki) → zleć go raz ponownie; dalej brakuje → wpisz `niesprawdzony` z powodem.

### Review

Agent `relay-reviewer`. Prompt zawiera wyłącznie te pola — bez własnych ocen, streszczeń kroków i hipotez:

```
Plan: docs/plans/<slug>/<slug>.md
Bazowy SHA: <sha>
SHA od: <sha>
Runda: <K>
Tryb: końcowy | pośredni: kroki <M>–<N>; cele: <numery>
Część: całość | A: cele i granice | B: obszar <ścieżki>
Scenariusze: docs/plans/<slug>/review/scenarios_r<K>.md
Poprzedni raport: docs/plans/<slug>/review/review_r<J>.md — sprawdź poprawki znalezisk i regresję
```

Linię `Scenariusze:` dodaj, gdy ten raport istnieje, a ostatnią tylko w kolejnej rundzie tego samego wpisu; `J` to jego poprzednia runda.

Agent działa w tle: czekaj na wynik (przy podziale na wszystkie części) i do tego czasu nie zmieniaj niczego w drzewie roboczym poza zapisem raportów części.

Agent nie zwrócił raportu w swoim formacie (awaria, limit) → uruchom go raz ponownie z tym samym promptem. Drugi raz to samo → zapytaj: spróbować później (wpis zostaje `[~]`, rundę dokończy „Wznowienie”) czy — gdy brakuje obszaru `B`… — zapisać zestawienie bez niego: obszar trafia do „Niezweryfikowane”, a werdykt to najwyżej `GOTOWE Z UWAGAMI`. Bez części `A` rundy nie zamykaj.

## 4. Zapisz raport

1. Po scenariuszach i po review porównaj `git status --short -uall` z wynikiem sprzed rundy, pomijając `review/` i `artifacts/scenarios_r{K}/`, a odcisk drzewa z notą. Różnica → od razu pokaż ją użytkownikowi; sam niczego nie cofaj.
2. Zapisz raport bez zmian do `review/review_r{K}.md` (utwórz `review/`, jeśli go nie ma). Przy podziale: części i zestawienie wg `references/split.md`.
3. Zamień notę rundy na pełną, z `decyzje: oczekują`.

## 5. Bramka: decyzja użytkownika

Pokaż werdykt, wynik każdego scenariusza i linie `Zmienione w kroku N` ze „Scenariusze”, potem zadaj jednym zestawem numerowane pytania, każde z ID znaleziska, rekomendacją i skutkiem opcji:

- **blokujące i istotne** (każde osobno): poprawić teraz, zaakceptować czy odłożyć — w review pośrednim z wyborem: do kroku N albo poza plan,
- **niezweryfikowane cele i warunki** (każdy osobno): użytkownik sprawdza i podaje wynik, sprawdzić w kroku poprawek czy zaakceptować bez weryfikacji,
- **scenariusz `nie działa`** — razem ze znaleziskiem recenzenta, które go dotyczy; dodatkowa opcja: zmienić scenariusz,
- **scenariusz `niesprawdzony`** (wspólna przyczyna → jedno pytanie, zamiast pytania o cel): dać dostęp / sprawdzić inaczej / przejąć go jako scenariusz użytkownika (z powodem w planie) / zaakceptować bez sprawdzenia / w `P*` także zostawić do `R`,
- **drobne** zbiorczo: liczba, lista ID i jedno wspólne pytanie.

To samo znalezisko z kilku części → jedno pytanie z wszystkimi ID. Nie ma o czym decydować → pomiń pytania, `decyzje: brak`.

Naprawa wymaga zmiany Celów, granic albo istniejącej decyzji → dodaj opcję „korekta planu”. Wybrana → zapisz decyzje (korekta z dopiskiem `korekta: trwa`), wpis review `[ ]`, `Status planu: w toku` i podaj polecenie `Nowa sesja: /relay-plan korekta docs/plans/<slug>/<slug>.md — <powód>`; punkt 6 pomiń, a pozostałe znaleziska „poprawić teraz” wymień z ID w `<powód>`, żeby korekta dodała dla nich kroki.

Odpowiedzi zapisz w jednym zapisie planu: wpisy w „Decyzje” (ID, jednozdaniowy opis znaleziska, decyzja, link do raportu — po tym następny recenzent pozna, co już rozstrzygnięto) oraz `decyzje: D…` w nocie rundy. Odłożone do kroku N dopisz do jego opisu i handoffu. Zaakceptowany wynik scenariusza dostaje w raporcie dopisek, np. `niesprawdzony → D9`.

Nic nie idzie do poprawy, a odpowiedź odblokowała albo zmieniła scenariusz → w tej samej rundzie zleć `relay-verifier` tylko ten scenariusz i wróć do bramki; review się nie powtarza.

## 6. Są poprawki — dodaj kroki

Wykonaj `references/fix-round.md`: kroki poprawek w planie, handoff pierwszego i powrót wpisu review do `[ ]`. `Tryb: lekki` → zrealizuj te kroki od razu w tej sesji (`relay-step`), a po nich zacznij kolejną rundę od punktu 2.

## 7. Bez poprawek — zamknij wpis

Najpierw sprawdź odcisk drzewa: kod się zmienił od review → powiedz, w których plikach, i zamiast zamknięcia zaproponuj kolejną rundę (wpis `[ ]`, punkt 2). Użytkownik jej nie chce → pliki i zgodę zapisz w „Decyzje”, potem zamknij wpis.

**Wyniki z wcześniejszej rundy** — w `R` raport ma wiersze agenta „z rundy J” bez `→ D<n>`, a po tamtej rundzie zmieniło się coś poza testami i dokumentacją → zleć je teraz `relay-verifier` w tej samej rundzie i zastąp wiersze. Któryś nie działa → bramka z punktu 5.

**Scenariusze użytkownika** — wiersze `oczekuje` w raporcie, dopiero teraz, gdy nic nie zostało do poprawy. Dopisz w nocie `, scenariusze użytkownika: oczekują`, pokaż całą sekcję „Scenariusze użytkownika” z raportu i poproś o wszystkie wyniki naraz: w rozmowie albo w polach `Wynik:` w pliku. Odpowiedzi przepisz do tabeli (dowód: `użytkownik, <data>`) i usuń dopisek z noty.

- `nie działa` albo „nie sprawdzam” (= `niesprawdzony`) → w nocie `decyzje: oczekują` i bramka z punktu 5. Po poprawkach zapytaj, które z już potwierdzonych powtórzyć, z rekomendacją wg zakresu poprawek; pozostałe przepisz „z rundy J”.
- Brak odpowiedzi → wpis zostaje `[~]`, plan `w review`; zakończ poleceniem `/relay-review docs/plans/<slug>/<slug>.md`.

**`P*`** — w jednym zapisie: `[x]`, `HEAD po review:` wg „Wpis i nota review” i `Status planu: w toku`, a gdy wszystkie kroki realizacyjne są zamknięte — `gotowy do review`. SHA bierz z pola „Zakres” raportu, bo commity, które doszły po review, mają trafić do diffu następnej rundy. Obszar bez review (część nie wróciła) → `HEAD po review: brak — obszar bez review`.

**`R`** — dopisz na końcu planu sekcję `## Podsumowanie`:

- zmiany w krokach (z not w „Kolejność prac”),
- cele osiągnięte lub nie — z dowodami z raportów (przed → po, gdzie da się zmierzyć),
- wyniki scenariuszy z linkiem do ostatniego raportu; zaakceptowane porażki i niesprawdzone wymień wprost,
- odchylenia od planu i decyzje użytkownika,
- znaleziska zaakceptowane i odłożone ze wszystkich rund, z linkami do raportów w `review/`,
- co zostało poza zakresem, proponowane dalsze kroki,
- pułapki z „Środowisko i pułapki”, które warto przenieść do konwencji repozytorium — jako propozycja, bez zmiany tych plików.

Potem w jednym zapisie: wpis `[x]` i `Status planu: zakończony`.

## 8. Zakończ

Uruchom „Kontrolę spójności”. Podaj werdykt, link do raportu (i podsumowania), propozycję komunikatu commita z pytaniem, czy commitować (kontrakt: „Gałąź i commit”), oraz — gdy plan trwa — polecenie startu następnego wpisu: `Nowa sesja: /relay-step docs/plans/<slug>/<slug>.STEP{N}.md` albo `/relay-review docs/plans/<slug>/<slug>.md`.

## Review planu przed startem

Gdy żaden krok nie ruszył, review dotyczy samego planu. Zleć go agentowi `relay-plan-reviewer`; prompt to wyłącznie ścieżka planu. Zapisz wynik bez zmian w `review/plan_check.md` (zastępuje poprzedni), pokaż go i zakończ — bez zmiany statusu, bez wpisu w „Kolejność prac”, bez numeru rundy. Są braki → podaj polecenie `/relay-plan korekta docs/plans/<slug>/<slug>.md — braki z review/plan_check.md`.

## Wywołanie z relay-run

- Dotyczy wpisów `P*` i `R`. Bramka z punktu 5 zostaje — orkiestrator zadaje ją użytkownikowi, tak samo prosi o wyniki jego scenariuszy.
- Punkt 8: zamiast polecenia startu wróć do pętli orkiestratora (przy korekcie planu — do jej kroku 5) — kroki poprawek i kolejne kroki, także w trybie lekkim, realizuje `relay-runner`, a wpis review z `[ ]` wraca jako kolejna runda.
- Commit wg polityki ustalonej na starcie `relay-run`, bez osobnego pytania (chyba że polityka to „pytaj”). Po review obejmuje tylko katalog planu; po zamknięciu `R` robi go dopiero `relay-run` w swoim „Zakończeniu”.
- Wynik rundy (wpis, runda, werdykt, decyzje) dopisz do `artifacts/run.md`.
