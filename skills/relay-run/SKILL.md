---
name: relay-run
description: Orkiestrator sztafety relay - z jednej sesji prowadzi plan docs/plans/{slug}/{slug}.md od następnego otwartego wpisu do końcowego review albo wznawia przerwany przebieg. Kroki zleca subagentowi relay-runner, review agentowi relay-reviewer, commituje wg ustaleń ze startu i wraca do użytkownika tylko z pytaniami i blokadami. Frazy - "uruchom relay", "wznów relay", "kontynuuj przebieg", "zrealizuj cały plan X", "poprowadź sztafetę", "zrealizuj kroki w subagentach", "relay-run".
---

# relay-run — orkiestrator sztafety

Najpierw załaduj skill `relay-contract` — statusy, „Kolejność prac”, „Stan repozytorium”, „Gałąź i commit”, „Wynik kroku”.

Działa w **sesji głównej**, bo tylko ona rozmawia z użytkownikiem. Działasz jako subagent → zatrzymaj się i zwróć: „relay-run wymaga sesji głównej”. Kroki realizuje agent `relay-runner` (skill `relay-step` w trybie subagenta), scenariusze — `relay-verifier`, review — `relay-reviewer`, oba wg procedury `relay-review`.

Orkiestrator nie czyta kodu i go nie zmienia, nawet przy drobnym kroku. Zna plan, wyniki subagentów i polecenia kontrolne — dzięki temu jego kontekst wystarcza na cały plan. Pisze tylko w katalogu planu `docs/plans/<slug>/` (ścieżki niżej są względem niego); poza nim używa tylko gita oraz komend buildu, testów i lintera z planu.

## 1. Start — bramka

1. **Plan:** ścieżka, slug albo „kontynuuj” (plan, którego `artifacts/run.md` ma `Stan przebiegu: trwa` albo `przerwany`). Czytaj tylko: nagłówek, Cele, Decyzje, Otwarte pytania, Środowisko i pułapki, Zmiany tymczasowe, Kolejność prac.
   - `Status planu: szkic` → zatrzymaj się i podaj: `Nowa sesja: /relay-plan docs/plans/<slug>/<slug>.md`.
   - w „Decyzje” jest `korekta: trwa` → zatrzymaj się wg „Kolejność prac” kontraktu.
   - `Status planu: zakończony` → `run.md` ma jeszcze `trwa`: dokończ sekcję „Zakończenie”; inaczej podaj link do „Podsumowania” i zakończ.
2. **Poprzedni przebieg:** jest `artifacts/run.md` → zastosuj różnice z „Przerwanie i wznowienie”.
3. **Kontrola spójności.** `BŁĄD` w samej formie (link, stopka, status) popraw; pozostałe pokaż użytkownikowi.
4. **Gałąź i drzewo:** `git branch --show-current` i `git status --short -uall`.
   - Gałąź inna niż `Gałąź robocza` → zapytaj: przełączyć czy zmienić nagłówek planu.
   - Niezacommitowane zmiany kroków planu (pliki z `Pliki kroku:` zamkniętych kroków) przy polityce z commitami → zaproponuj ich commit przed pętlą.
   - Pozostałe niezacommitowane pliki spoza katalogu planu i spoza `Pliki kroku:` zamkniętych kroków → zapytaj, co z nimi: zostawić, zacommitować osobno czy użytkownik je usunie. Bez pytania zostają pliki opisane w „Przebieg” kroku `[~]` (o nieopisane zapytaj też, czy należą do niego) i te, które handoff następnego kroku wymienia jako objęte planem.
5. **Pytania** — jeden zestaw, numerowany, z rekomendacją (gdy jest narzędzie do pytań wielokrotnego wyboru — użyj go), razem z pytaniami z punktów 3–4:
   1. **Zakres:** do review końcowego włącznie (rekomendowane) / do wskazanego wpisu włącznie, np. kroku 4 albo `P1` / tylko następny wpis.
   2. **Commity:** po każdym kroku z komunikatem z wyniku (rekomendowane — osobny diff i łatwe wycofanie kroku) / pytaj po każdym kroku / bez commitów.
   3. **Gałąź** — tylko gdy bieżąca jest docelowa, commity są przewidziane, a w „Decyzje” nie ma na nie zgody: utworzyć nową, z nazwą wg „Gałąź i commit” (rekomendowane) / zostać, co jest zgodą na commity na docelowej.
   4. **Pauzy:** tylko na pytaniach i blokadach (rekomendowane) / po każdym wpisie.
   5. **Otwarte pytania** planu bez dopisku `→ D<n>`, dotyczące kroków w zakresie — żeby nie wracały w trakcie.
6. **Zapisz, zanim ruszysz pętlę:**
   - odpowiedzi → „Decyzje” i dopisek `→ D<n>` przy pytaniu,
   - ustawienia → nagłówek `artifacts/run.md` ze `Stan przebiegu: trwa`,
   - nowa gałąź → `git switch -c <nazwa>`, `Gałąź robocza` w planie i `Gałąź:` w następnym handoffie,
   - pliki, o których użytkownik zdecydował w punkcie 4 → „Zmiany spoza runnera” (sekcja 2).
7. **Na wybranej gałęzi:** sprawdź Bazowy SHA wg kontraktu, potem zrób commity uzgodnione w punkcie 4.

## 2. Pętla

Przed każdym obiegiem ustal następny wpis z planu od nowa, wg „Kolejność prac” kontraktu i w granicach zakresu. Kroki z podziału i kroki poprawek należą do zakresu wpisu, z którego powstały.

- `P*` albo `R` → sekcja „Review”.
- Krok realizacyjny → kroki 1–5 niżej. Zawsze po kolei — nigdy dwóch subagentów kroków naraz, bo dzielą drzewo robocze.
- Nic w zakresie → sekcja „Zakończenie”.

1. **Handoff:** `szkic` przy zamkniętym poprzednim kroku nie blokuje — uzupełni go sesja kroku. `szkic` przy otwartym poprzednim albo w STEP1 → blokada. Otwarte pytania planu bez dopisku `→ D<n>`, które dotyczą tego kroku, a których użytkownik jeszcze nie widział (np. dodał je poprzedni krok) → zadaj teraz i zapisz odpowiedzi jak na starcie.
2. **Uruchom `relay-runner`.** Prompt zawiera wyłącznie ścieżkę handoffu i „tryb subagenta”; przy wznowieniu także „wznowienie po decyzjach D…” albo „wznowienie po przerwaniu”. Bez własnych streszczeń i wskazówek — wiedza idzie przez plan i handoff.
3. **Czekaj na wynik.** Subagent może działać w tle: do jego zakończenia nie zmieniaj plików ani gałęzi, nie commituj, nie uruchamiaj buildu i nie edytuj planu. Gdy użytkownik w tym czasie coś zdecyduje, zapisz to po wyniku.
4. **Zapisz wiersz w `run.md`**, potem według statusu:
   - `WYKONANY` / `CZĘŚCIOWY` → „Kontrola po kroku”, „Commit”, następny obieg. Niepuste „Zmiana założeń kolejnych kroków” pokaż i idź dalej. Pauza, jeśli wybrana.
   - `PYTANIE` → **bramka:** przedstaw pytania z wyniku — krok, kontekst, opcje, skutki, rekomendacja. Odpowiedzi zapisz w „Decyzje” (`użytkownik`, data) i jako wpis w „Przebieg” kroku. Uruchom nowego `relay-runner` dla tego samego kroku.
   - `BLOKADA` → pokaż, czego potrzeba, i zapytaj: użytkownik to zrobi i poda wynik (zapisz go w „Przebieg” i wznów krok) / pominąć krok („Pominięcie kroku”) / korekta planu / przerwać przebieg.
   - `REVIEW` → ustal następny wpis ponownie. Plan znowu wskazuje ten sam krok → blokada.
5. **Wybrana „korekta planu”** (tu, w pytaniu z kroku albo w bramce review) → zapisz decyzję i powód w „Decyzje” z dopiskiem `korekta: trwa`, w `run.md` wiersz `KIERUNEK` i przejdź do „Zakończenia”. Planu nie koryguj sam.

**Zmiany spoza runnera.** Każdą zmianę w drzewie, której nie zrobił runner bieżącego kroku — pracę użytkownika przy blokadzie, plik zmieniony w trakcie przebiegu, wycofanie zmian — wpisz do „Przebieg” najbliższego otwartego kroku: pliki, skąd się wzięły, „zaakceptowane przez użytkownika”. Bez tego runner zgłosi rozjazd. Nie ma już otwartego kroku albo następny wpis to `P*` → zapisz to także w „Decyzje”, żeby recenzent nie wziął tych plików za zmianę spoza planu. Pliki, które mają zostać poza commitami, dopisz też do `Pliki zaakceptowane` w `run.md`.

### Kontrola po kroku

Bez czytania kodu:

- w planie krok `[x]` z notą, w jego „Przebieg” jest `Pliki kroku:`; przy `CZĘŚCIOWY` także nowy krok z kolejną literą i gotowym handoffem,
- po ostatnim kroku realizacyjnym plan ma `Status planu: gotowy do review`,
- „Kontrola spójności” przechodzi,
- build, testy i linter z „Środowisko i pułapki” spełniają kryterium z „Stan wyjściowy i kryterium ukończenia” kontraktu, poza porażkami przyjętymi w „Decyzje”. Pełne wyjście kieruj do pliku poza repozytorium; pokaż podsumowanie i nowe porażki. Plan nie ma stanu wyjściowego → o porażki zapytaj,
- zestaw plików od HEAD z następnego handoffu `gotowy` zgadza się z jego `Zmienione od HEAD:`. Różnica albo `Pliki spoza kroku:` w „Przebieg”, których nie ma na liście zaakceptowanej → pokaż i zapytaj: dołączyć do commita / zostawić / użytkownik usunie. Potem „Zmiany spoza runnera”.

Błąd w samej formie plików planu popraw. Inna niezgodność → nie idź dalej i nie commituj; zapisz w `run.md` zwrot `BLOKADA` i zapytaj: wznowić krok (rekomendowane) / przyjąć mimo to (wpis w „Decyzje”) / korekta planu / przerwać. Wznowienie: cofnij krok do `[~]`, a `gotowy do review` do `w toku`, opisz niezgodność w jego „Przebieg” i uruchom runnera z „wznowienie po decyzjach D…” albo „po przerwaniu”.

### Commit

Po pozytywnej kontroli, gdy polityka to przewiduje:

1. Sprawdź, że bieżąca gałąź to `Gałąź robocza`. Lista wg „Gałąź i commit” kontraktu, z plikami dołączonymi decyzją użytkownika. Plik z listy zaakceptowanej, który zmienił też krok → zapytaj, bo commit obejmie obie zmiany.
2. Polityka „pytaj” → pokaż komunikat i listę, zapytaj. Odmowa → idź dalej; te pliki wejdą do następnej propozycji.
3. `git reset` i `git add` z kontraktu, potem `git diff --cached --stat`: pliki, których nie dodaje się bez pytania → `git restore --staged -- <plik>`, skreśl je z listy (z katalogu planu — wyklucz też w commicie) i zapytaj.
4. `git commit` z kontraktu, z komunikatem z pola `Commit` wyniku. Brak pola → ułóż komunikat z noty kroku. Hook odrzucił commit → niezgodność jak w „Kontroli po kroku”; nie omijaj hooka.
5. SHA wpisz do `run.md` (wejdzie do następnego commita). `git status --short -uall` pokazuje coś poza katalogiem planu i listą zaakceptowaną → pokaż i zapytaj jak w „Kontroli po kroku”.

Lista pusta albo polityka bez commitów → w `run.md` wpisz „bez commita”; pliki planu wejdą do następnego.

### Pominięcie kroku

1. **Ustal pliki kroku**, który nie ma jeszcze `Pliki kroku:`. Przy commitach po każdym kroku: `git status --short -uall` bez katalogu planu i listy zaakceptowanej. W pozostałych przypadkach: zestaw plików od HEAD z jego handoffu bez jego `Zmienione od HEAD:`, plus pliki wymienione w jego „Przebieg”.
2. **Zapytaj, co z nimi:**
   - zostawić — całość albo wskazane pliki,
   - wycofać — po potwierdzeniu listy `git restore --staged --worktree -- <pliki>` i usunięcie nowych. Tylko wg zasady „Wycofanie zmian” z kontraktu.
3. **Zapisz:** decyzja w „Decyzje”; w „Przebieg” kroku `Pliki kroku:` z tym, co zostało, albo „brak”; krok `[-]` z powodem. Był to ostatni krok realizacyjny → `Status planu: gotowy do review`.
4. **Zostały zmiany** → „Kontrola spójności” oraz build, testy i linter jak w „Kontroli po kroku”; nowe porażki → zapytaj: wycofać zmiany czy zostawić (porażki i krok, który je naprawi, w „Decyzje”). Potem „Commit”; komunikat mówi, że krok pominięto, a zmiany są częściowe.

### Zabezpieczenia pętli

- **Trzeci zwrot.** Ten sam krok trzeci raz wraca z `PYTANIE` albo `BLOKADA` (liczy się sama liczba zwrotów, blokady z kontroli też) → oprócz pytania pokaż historię zwrotów z `run.md` i zapytaj o kierunek: kontynuować / podzielić krok / korekta planu / przerwać. Decyzja o kierunku zeruje licznik; zapisz ją w `run.md`. „Podzielić” → podział zapisz w „Decyzje” i „Przebieg” kroku, runner zwróci `CZĘŚCIOWY`.
- **Drugi podział.** Ten sam krok wyjściowy drugi raz daje `CZĘŚCIOWY` (3 → 3b → 3c) → przed następnym krokiem zapytaj: kontynuować czy korekta planu.
- **Brak poprawnego „Wyniku kroku”** (awaria, limit, inny format). Upewnij się, że subagent już nie działa, zapisz `BRAK WYNIKU` i uruchom ten sam krok raz ponownie: zamknięty już `[x]` — runner tylko odtworzy wynik; otwartemu wpisz przedtem do „Przebieg” „sesja przerwana” z listą plików kroku (jak w „Pominięcie kroku”). Drugi raz z rzędu → blokada.
- **Trzecia runda** tego samego wpisu review z werdyktem `WYMAGA POPRAWEK` → w bramce decyzji zapytaj też o kierunek: kolejne poprawki / zaakceptować znaleziska / korekta planu / przerwać. Korekta → zapisz decyzje o znaleziskach, wpis review wraca do `[ ]`, a plan do `w toku`; dalej krok 5 z „Pętli”.

## 3. Review

Załaduj skill `relay-review` i wykonaj jego procedurę w tej sesji dla wpisu `P*` albo `R` (sekcja „Wywołanie z relay-run”); wpis `[~]` wznawia od miejsca przerwania. Decyzje o znaleziskach podejmuje użytkownik.

Użytkownik nie podaje jeszcze wyników swoich scenariuszy → wpis zostaje `[~]`; przejdź do „Zakończenia” ze stanem `przerwany`.

Po rundzie: wiersz w `run.md`, commit samego katalogu planu wg polityki (po zamknięciu `R` — dopiero w „Zakończeniu”) i powrót do pętli (wybrano korektę planu → jej krok 5): kroki poprawek stoją przed wpisem review, więc następny wpis wskaże je sam.

## 4. Zakończenie

1. `run.md`: ostatni wiersz i `Stan przebiegu: zakończony` (zakres wykonany) albo `przerwany` (przerwanie, korekta planu, czekanie na scenariusze użytkownika).
2. Zakres wykonany albo czekanie na scenariusze użytkownika → commit katalogu planu wg polityki; jego SHA podaj tylko w odpowiedzi.
3. Krótko dla użytkownika: zrealizowane i pominięte kroki, decyzje podjęte w trakcie, commity (SHA) albo lista niezacommitowanych plików, werdykt review, scenariusze czekające na użytkownika, link do „Podsumowania”, co zostało.
4. Polecenia, gdy coś zostało:
   - korekta planu: `Nowa sesja: /relay-plan korekta docs/plans/<slug>/<slug>.md — <powód>`, a potem `/relay-run docs/plans/<slug>/<slug>.md`,
   - pozostałe przypadki: `/relay-run docs/plans/<slug>/<slug>.md`.

## Przerwanie i wznowienie

Stan jest w plikach: statusy w planie, „Przebieg” kroków, `run.md`. Ponowne `/relay-run` zaczyna od „Start — bramka”, z różnicami:

- Zamiast pytań o zakres, commity i pauzy pokaż ustawienia z `run.md` i zapytaj, czy obowiązują. `Stan przebiegu: zakończony` → o zakres zapytaj na nowo, bo poprzedni jest wykonany. O pliki z jego listy zaakceptowanych nie pytaj ponownie. Przy `Stan przebiegu: trwa` upewnij się też, że przebieg nie działa w innej sesji.
- Ostatni zamknięty krok nie ma wiersza w `run.md` albo ma pustą kolumnę „Commit” → przed pętlą dokończ jego kontrolę i commit.
- Krok `[~]` z ostatnim zwrotem `PYTANIE` albo `BLOKADA` bez rozstrzygnięcia, także po „przerwij” → wróć do tej bramki bez uruchamiania runnera; pytanie jest w „Przebieg” kroku. Inaczej wznów go z „wznowienie po przerwaniu”.
- Wpis `P*` albo `R` ze statusem `[~]` → sekcja „Review” dokończy rundę.

## `artifacts/run.md`

Nowy przebieg tego samego planu aktualizuje nagłówek i dopisuje wiersze do tej samej tabeli.

```markdown
# Przebieg: <slug>

Stan przebiegu: trwa | zakończony | przerwany
Zakres: <do review końcowego | do wpisu … | tylko wpis …>
Commity: <po każdym kroku | pytaj | bez commitów>
Pauzy: <pytania i blokady | po każdym wpisie>
Gałąź: `<gałąź robocza>`
Pliki zaakceptowane: <niezacommitowane pliki zostawione za zgodą użytkownika | brak>

| Data | Krok | Zwrot nr | Status | Pytania i odpowiedzi | Commit |
|---|---|---|---|---|---|
| <data> | 3 | 1 | PYTANIE | Q3.1 → D7 | — |
| <data> | 3 | — | WYKONANY | — | `<sha>` |
| <data> | P1 | — | runda 1: WYMAGA POPRAWEK | R1-1 → D8, krok 3b | `<sha>` |
```

„Zwrot nr” liczy zwroty `PYTANIE` i `BLOKADA` kroku od ostatniej decyzji o kierunku. Statusy spoza „Wyniku kroku”: `BRAK WYNIKU`, `POMINIĘTY`, `KIERUNEK` (wybór w „Pytania i odpowiedzi”). „Commit” wypełnij po kontroli i commicie: SHA, „bez commita” albo „—” przy zwrocie.
