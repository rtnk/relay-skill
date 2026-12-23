---
name: relay-review
description: Niezależny review sztafety relay z docs/plans/{slug}/{slug}.md - końcowy, pośredni po kroku albo doraźny. Zleca go agentowi relay-reviewer (duży diff kilku naraz), zapisuje raport w review/, zbiera decyzje użytkownika i dopisuje do planu kroki poprawek albo „Podsumowanie”; wznawia przerwany review, a plan przed startem oddaje do kontroli agentowi relay-plan-reviewer. Frazy - "zrób review planu X", "review po kroku N", "podsumuj plan X", "zamknij plan X", "wznów review", "relay-review", albo plan ze statusem „gotowy do review” lub „w review”.
---

# relay-review — niezależny review i podsumowanie

Najpierw załaduj skill `relay-contract` — „Kolejność prac” (wpisy `P*` i `R`, nota, numer rundy), „Stan repozytorium”, szablony.

Ten skill działa w **sesji głównej** — tylko ona rozmawia z użytkownikiem, a review ma bramkę decyzji. Jeśli działasz jako subagent, zatrzymaj się i zwróć: „review wymaga sesji głównej”. Wywołuje go użytkownik albo orkiestrator `relay-run` (sekcja „Wywołanie z relay-run”).

Review ocenia wynik niezależnie od narracji wykonawców: agent dostaje plan i diff, a nie twoje wnioski.

Katalog planu to `docs/plans/<slug>/`; ścieżki niżej są względem niego.

## 1. Ustal, co zrobić

Przeczytaj nagłówek planu i „Kolejność prac”. Pierwszy pasujący przypadek:

- `Status planu: szkic` → zatrzymaj się i odeślij do `relay-plan`.
- `Status planu: zakończony` → powiedz to, wskaż „Podsumowanie” i zakończ.
- W „Decyzje” jest `korekta: trwa` → zatrzymaj się wg „Kolejność prac” kontraktu.
- Żaden krok realizacyjny nie jest `[~]`, `[x]` ani `[-]` → „Review planu przed startem”.
- `[~]` ma wpis `P*` albo `R` → „Wznowienie”.
- `[~]` ma krok realizacyjny → review dopiero po jego zamknięciu; podaj polecenie `/relay-step` dla tego kroku i zakończ.
- Pierwszy `[ ]` to `P*` albo `R` → runda dla tego wpisu, punkt 2.
- Pierwszy `[ ]` to krok realizacyjny:
  - prośba o review → **runda doraźna**: wstaw przed tym krokiem wpis `P{n}` (pierwszy wolny numer, format z szablonu planu), zakres: kroki zamknięte od poprzedniego `P*` i cele, które po nich da się sprawdzić; potem punkt 2,
  - prośba o podsumowanie albo zamknięcie planu → wymień otwarte kroki i zapytaj: review pośredni teraz, pominięcie kroków (kontrakt: „Pominięcie kroku”) czy powrót do realizacji.

## 2. Przygotuj rundę

1. Bieżąca gałąź inna niż `Gałąź robocza` → zapytaj. Sprawdź Bazowy SHA (kontrakt: „Stan repozytorium”), zanim policzysz diff. Baza się przesunęła → uzupełnij `artifacts/baseline.md` wg kontraktu, a porażki, których nie da się ustalić, zapisz tam jako nieustalone; recenzent nie policzy ich wtedy jako nowych.
2. Ustal `SHA od` — początek diffu do czytania. To `HEAD po review` z ostatniego wpisu `P*` `[x]`, jeśli jest w nim SHA i `git merge-base --is-ancestor <Bazowy SHA> <HEAD po review>` kończy się kodem 0; w każdym innym przypadku `Bazowy SHA`.
3. Zmierz diff: `git diff --shortstat <SHA od> -- . ':!docs/plans'` oraz pliki nieśledzone: `git ls-files --others --exclude-standard -- . ':!docs/plans'`. Orientacyjnie powyżej 1500 zmienionych linii albo 40 plików → „Podział dużego diffu”.
4. Policz „Odcisk drzewa”. Potem w jednym zapisie planu: wpis `[~]`, `Status planu: w review`, nota `Runda K: trwa; drzewo: <odcisk>` — przy podziale z listą części, np. `Runda K: trwa; drzewo: 3f2a9c1…; części: A, B: src/api, C: src/ui`.
5. Zachowaj wynik `git status --short -uall` do porównania po review.

### Odcisk drzewa

Skrót treści wszystkich plików poza katalogiem planów, także niezacommitowanych i nieśledzonych. Commit tych samych treści go nie zmienia, a indeks użytkownika zostaje nietknięty:

```bash
( idx=$(git rev-parse --git-path index); export GIT_INDEX_FILE=$(mktemp); cp -p "$idx" "$GIT_INDEX_FILE"
  git rm -rfq --cached --ignore-unmatch -- docs/plans && git add -A -- . ':!docs/plans' && git write-tree
  rm -f "$GIT_INDEX_FILE" )
```

**Kod się zmienił**, gdy odcisk różni się od zapisanego w nocie rundy, a `git diff --name-only <z noty> <bieżący>` pokazuje coś poza plikami użytkownika (tylko w `Pliki spoza kroku:` albo zaakceptowane). Diff zwraca błąd (inny klon) → licz to jako zmianę. Nota bez `drzewo:` → zapytaj, czy od review coś zmieniano.

## 3. Zleć review

Agent `relay-reviewer`. Prompt zawiera wyłącznie te pola — bez własnych ocen, streszczeń kroków i hipotez:

```
Plan: docs/plans/<slug>/<slug>.md
Bazowy SHA: <sha>
SHA od: <sha>
Runda: <K>
Tryb: końcowy | pośredni: kroki <M>–<N>; cele: <numery>
Część: całość | A: cele i granice | B: obszar <ścieżki>
Poprzedni raport: docs/plans/<slug>/review/review_r<J>.md — sprawdź poprawki znalezisk i regresję
```

Ostatnią linię dodaj tylko w kolejnej rundzie tego samego wpisu; `J` to jego poprzednia runda.

Agent działa w tle: czekaj na wynik (przy podziale na wszystkie części) i do tego czasu nie zmieniaj niczego w drzewie roboczym poza zapisem raportów części.

Agent nie zwrócił raportu w swoim formacie (awaria, limit) → uruchom go raz ponownie z tym samym promptem. Drugi raz to samo → zapytaj: spróbować później (wpis zostaje `[~]`, rundę dokończy „Wznowienie”) czy — gdy brakuje obszaru `B`… — zapisać zestawienie bez niego: obszar trafia do „Niezweryfikowane”, a werdykt to najwyżej `GOTOWE Z UWAGAMI`. Bez części `A` rundy nie zamykaj.

### Podział dużego diffu

- `A: cele i granice` — cele, warunki, zakres, zmiany tymczasowe, noty wykonawców; jako jedyna uruchamia build i testy.
- `B`, `C`… — po jednym agencie na obszar (moduł, warstwa), każdy poniżej progu z punktu 2: pełny diff swoich ścieżek, bez buildu i testów.
- Obszary są rozłączne i razem pokrywają wszystkie pliki od `SHA od`, także nieśledzone. Sprawdź to: zestaw plików (kontrakt) policzony osobno dla ścieżek każdego obszaru, złożony razem, ma dać cały zestaw bez powtórzeń. Najłatwiej umykają pliki usunięte i przeniesione między obszarami.
- Uruchom wszystkie części równolegle.

## 4. Zapisz raport

1. Porównaj `git status --short -uall` z wynikiem sprzed review, pomijając `review/`, a odcisk drzewa z notą. Różnica → od razu pokaż ją użytkownikowi; sam niczego nie cofaj.
2. Zapisz raport bez zmian do `review/review_r{K}.md` (utwórz `review/`, jeśli go nie ma). Przy podziale każdą część zapisz bez zmian zaraz po jej powrocie do `review/review_r{K}_A.md`, `_B.md`…, a w `review/review_r{K}.md` zestawienie:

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

3. Zamień notę rundy na pełną, z `decyzje: oczekują`.

## 5. Bramka: decyzja użytkownika

Pokaż werdykt i zadaj jednym zestawem numerowane pytania, każde z ID znaleziska, rekomendacją i skutkiem opcji:

- **blokujące i istotne** (każde osobno): poprawić teraz, zaakceptować czy odłożyć — w review pośrednim z wyborem: do kroku N albo poza plan,
- **niezweryfikowane cele i warunki** (każdy osobno): użytkownik sprawdza i podaje wynik, sprawdzić w kroku poprawek czy zaakceptować bez weryfikacji,
- **drobne** zbiorczo: liczba, lista ID i jedno wspólne pytanie.

To samo znalezisko z kilku części → jedno pytanie z wszystkimi ID. Nie ma o czym decydować → pomiń pytania, `decyzje: brak`.

Naprawa wymaga zmiany Celów, granic albo istniejącej decyzji → dodaj opcję „korekta planu”. Wybrana → zapisz decyzje (korekta z dopiskiem `korekta: trwa`), wpis review `[ ]`, `Status planu: w toku` i podaj polecenie `Nowa sesja: /relay-plan korekta docs/plans/<slug>/<slug>.md — <powód>`; punkt 6 pomiń, a pozostałe znaleziska „poprawić teraz” wymień z ID w `<powód>`, żeby korekta dodała dla nich kroki.

Odpowiedzi zapisz w jednym zapisie planu: wpisy w „Decyzje” (ID, jednozdaniowy opis znaleziska, decyzja, link do raportu — po tym następny recenzent pozna, co już rozstrzygnięto) oraz `decyzje: D…` w nocie rundy. Odłożone do kroku N dopisz do jego opisu i handoffu.

## 6. Są poprawki — dodaj kroki

1. Pogrupuj znaleziska w jak najmniej kroków mieszczących się w jednej sesji; zakres kroku = ID znalezisk. Numer i miejsce wg „Kolejność prac” w kontrakcie: przed `P*` pierwsza wolna litera po ostatnim kroku (`3b`), przed `R` kolejny numer.
2. Napisz ich handoffy wg szablonu — pierwszy kompletny z `Handoff: gotowy`, kolejne jako szkice:
   - „Stan repozytorium” — bieżący; „Stan po kroku K” — ostatni zamknięty krok, z jego „Przebieg”, i link do raportu,
   - „Pliki i symbole” — kotwice z raportu; brakującą oznacz „do potwierdzenia w kroku {N}”,
   - „Weryfikacja” — dla każdego ID sprawdzenie, które pokaże, że znalezisko zniknęło, oraz metody z planu dla dotkniętych celów i warunków.
3. Potem w jednym zapisie planu: wpisy kroków bezpośrednio przed wpisem review, wpis review z powrotem `[ ]` (noty rund zostają), `Status planu: w toku`.

   ```markdown
   3b. [ ] **Poprawki po review pośrednim.** Zakres: R1-1, R1-2. Handoff: [`STEP3b`](<slug>.STEP3b.md)

   P1. [ ] **Review pośredni po kroku 3.** Zakres: kroki 1–3; cele: 1, 2.
      Runda 1: [raport](review/review_r1.md), drzewo: 3f2a9c1…, werdykt: WYMAGA POPRAWEK, decyzje: D4–D5
   ```

Handoffu następnego kroku realizacyjnego za `P*` nie zmieniaj, poza dopisaniem znalezisk odłożonych do niego — zaktualizuje go ostatni krok poprawek przy zamykaniu.

## 7. Bez poprawek — zamknij wpis

Najpierw sprawdź odcisk drzewa: kod się zmienił od review → powiedz, w których plikach, i zamiast zamknięcia zaproponuj kolejną rundę (wpis `[ ]`, punkt 2). Użytkownik jej nie chce → pliki i zgodę zapisz w „Decyzje”, potem zamknij wpis.

**`P*`** — w jednym zapisie: `[x]`, `HEAD po review:` wg kontraktu i `Status planu: w toku`, a gdy wszystkie kroki realizacyjne są zamknięte — `gotowy do review`. SHA bierz z pola „Zakres” raportu, bo commity, które doszły po review, mają trafić do diffu następnej rundy. Obszar bez review (część nie wróciła) → `HEAD po review: brak — obszar bez review`.

**`R`** — dopisz na końcu planu sekcję `## Podsumowanie`:

- zmiany w krokach (z not w „Kolejność prac”),
- cele osiągnięte lub nie — z dowodami z raportów (przed → po, gdzie da się zmierzyć),
- odchylenia od planu i decyzje użytkownika,
- znaleziska zaakceptowane i odłożone ze wszystkich rund, z linkami do raportów w `review/`,
- co zostało poza zakresem, proponowane dalsze kroki,
- pułapki z „Środowisko i pułapki”, które warto przenieść do konwencji repozytorium — jako propozycja, bez zmiany tych plików.

Potem w jednym zapisie: wpis `[x]` i `Status planu: zakończony`.

## 8. Zakończ

Uruchom „Kontrolę spójności”. Podaj werdykt, link do raportu (i podsumowania), propozycję komunikatu commita z pytaniem, czy commitować (kontrakt: „Gałąź i commit”), oraz — gdy plan trwa — polecenie startu następnego wpisu: `Nowa sesja: /relay-step docs/plans/<slug>/<slug>.STEP{N}.md` albo `/relay-review docs/plans/<slug>/<slug>.md`.

## Wznowienie

Wpis review ma `[~]`; `K` bierz z jego ostatniej noty. Bieżąca gałąź inna niż `Gałąź robocza` → zapytaj. Potem:

- **Nie ma `review/review_r{K}.md`** → powtórz rundę z tym samym `K` od punktu 2. Przy podziale najpierw porównaj odcisk drzewa z notą, zanim ją nadpiszesz: kod albo baza się zmieniły → cała runda od nowa; bez zmian → zleć tylko części z noty bez pliku `review_r{K}_*.md`, a gdy wszystkie są — zrób samo zestawienie.
- **Raport jest, a nota ma `trwa` albo `decyzje: oczekują`** → uzupełnij notę i przejdź od razu do bramki (punkt 5). Kod się zmienił → powiedz o tym już w bramce i zaproponuj kolejną rundę.
- **Decyzje są zapisane** → dokończ punkt 6 (brakujące handoffy i wpisy) albo 7.

## Review planu przed startem

Gdy żaden krok nie ruszył, review dotyczy samego planu. Zleć go agentowi `relay-plan-reviewer`; prompt to wyłącznie ścieżka planu. Zapisz wynik bez zmian w `review/plan_check.md` (zastępuje poprzedni), pokaż go i zakończ — bez zmiany statusu, bez wpisu w „Kolejność prac”, bez numeru rundy. Są braki → podaj polecenie `/relay-plan korekta docs/plans/<slug>/<slug>.md — braki z review/plan_check.md`.

## Wywołanie z relay-run

- Dotyczy wpisów `P*` i `R`. Bramka z punktu 5 zostaje — orkiestrator zadaje ją użytkownikowi.
- Punkt 8: zamiast polecenia startu wróć do pętli orkiestratora (przy korekcie planu — do jej kroku 5) — kroki poprawek i kolejne kroki realizuje `relay-runner`, a wpis review z `[ ]` wraca jako kolejna runda.
- Commit wg polityki ustalonej na starcie `relay-run`, bez osobnego pytania (chyba że polityka to „pytaj”). Po review obejmuje tylko katalog planu; po zamknięciu `R` robi go dopiero `relay-run` w swoim „Zakończeniu”.
- Wynik rundy (wpis, runda, werdykt, decyzje) dopisz do `artifacts/run.md`.
