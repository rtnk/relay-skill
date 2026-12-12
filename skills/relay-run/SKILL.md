---
name: relay-run
description: Orkiestrator sztafety relay - z jednej sesji prowadzi plan docs/plans/{slug}/{slug}.md od pierwszego niewykonanego kroku do review, zlecając każdy krok subagentowi relay-runner, a review agentowi relay-reviewer; pytania o decyzje zbiera i zadaje użytkownikowi, odpowiedzi zapisuje w planie i wznawia pracę. Frazy - "uruchom relay", "zrealizuj cały plan X", "poprowadź sztafetę", "zrealizuj kroki w subagentach", "relay-run".
---

# relay-run — orkiestrator sztafety

Najpierw załaduj skill `relay-contract` — statusy, „Wynik kroku”, „Kontrola spójności”.

Działa w **sesji głównej** — tylko ona może uruchamiać subagentów i rozmawiać z użytkownikiem. Kroki realizuje agent `relay-runner` (skill `relay-step` w trybie subagenta), review — agent `relay-reviewer` wg procedury `relay-review`.

Orkiestrator nie czyta kodu i sam go nie zmienia, nawet przy drobnym kroku. Zna tylko plan, wyniki subagentów i polecenia kontrolne — dzięki temu jego kontekst wystarcza na cały plan. Katalog planu to `docs/plans/<slug>/`; ścieżki niżej są względem niego.

## 1. Start — bramka

1. Ustal plan: ścieżka, slug albo „kontynuuj”. Z planu czytaj tylko: nagłówek, Cele, Otwarte pytania, Kolejność prac, Środowisko i pułapki.
2. Jest `artifacts/run.md` z poprzedniego przebiegu → pokaż jego ustawienia i zapytaj, czy obowiązują.
3. `git status --short` — niezacommitowane zmiany spoza katalogu planu → zapytaj, co z nimi zrobić. Commit po kroku wymaga czystego drzewa na starcie.
4. Zadaj jednym zestawem numerowanych pytań, z rekomendacją (gdy jest narzędzie do pytań wielokrotnego wyboru — użyj go):
   1. **Zakres:** do review włącznie (rekomendowane) / do kroku M / tylko krok N.
   2. **Commity:** po każdym kroku z komunikatem z wyniku (rekomendowane — osobny diff i łatwe wycofanie kroku) / pytaj po każdym kroku / bez commitów.
   3. **Pauzy:** tylko na pytaniach i blokadach (rekomendowane) / po każdym kroku.
   4. Otwarte pytania z planu dotyczące kroków w zakresie — żeby nie wracały w trakcie.
5. Odpowiedzi na otwarte pytania → „Decyzje” w planie. Ustawienia przebiegu → nagłówek `artifacts/run.md`.

## 2. Pętla kroków

Kolejny krok: pierwszy `[~]`, a jeśli go nie ma — pierwszy `[ ]` w „Kolejność prac”, w granicach zakresu. Zawsze po kolei — nigdy dwóch subagentów kroków naraz, bo dzielą drzewo robocze.

1. **Przed startem:** handoff ma `Handoff: gotowy`; inaczej — blokada dla użytkownika.
2. **Uruchom `relay-runner`.** Prompt zawiera wyłącznie ścieżkę handoffu i „tryb subagenta”; przy wznowieniu także „wznowienie po decyzjach D…”. Bez własnych streszczeń i wskazówek — wiedza idzie przez plan i handoff.
3. **Zapisz wynik w `run.md`:** data, krok, status, pytania, odpowiedzi, commit.
4. **Według statusu:**
   - `WYKONANY` / `CZĘŚCIOWY` → kontrola po kroku, commit wg polityki, następny krok. Pauza, jeśli wybrana.
   - `PYTANIE` → **bramka:** przedstaw pytania z wyniku — krok, kontekst, opcje, skutki, rekomendacja. Odpowiedzi zapisz w „Decyzje” (`użytkownik`, data) i jako wpis w „Przebieg” kroku. Uruchom nowego `relay-runner` dla tego samego kroku.
   - `BLOKADA` → pokaż, czego potrzeba, i zapytaj: zrobisz to i podasz wynik (zapisz go w „Przebieg” i wznów krok) / pomiń krok (`[-]` z powodem) / przerwij przebieg.
   - `REVIEW` → punkt 3.
5. **Brak postępu:** ten sam krok trzeci raz wraca z `PYTANIE` albo `BLOKADA` bez nowych wpisów w „Przebieg” → przerwij pętlę i zapytaj o kierunek.

### Kontrola po kroku

Bez czytania kodu:

- w planie krok `[x]` z notą; przy `CZĘŚCIOWY` także nowy krok `{N}b` z gotowym handoffem,
- następny handoff ma `Handoff: gotowy` albo plan `Status planu: gotowy do review`,
- „Kontrola spójności” z kontraktu przechodzi,
- build i testy z „Środowisko i pułapki” — pokaż tylko wynik końcowy,
- pole „Zmiana założeń kolejnych kroków” niepuste → pokaż użytkownikowi i zapytaj, czy kontynuować.

Coś się nie zgadza z wynikiem subagenta → nie idź dalej; przedstaw to jako blokadę.

### Commit

Po pozytywnej kontroli, gdy polityka to przewiduje: `git add -A` (drzewo było czyste na starcie), commit z komunikatem z pola `Commit`, SHA do `run.md`. Polityka „pytaj” → pokaż komunikat i zapytaj.

## 3. Review

`Status planu: gotowy do review` i review w zakresie → załaduj skill `relay-review` i wykonaj jego procedurę w tej sesji (sekcja „Wywołanie z relay-run”). Decyzje o znaleziskach podejmuje użytkownik. Kroki poprawek wracają do pętli z punktu 2. Po trzeciej rundzie bez werdyktu `GOTOWE` — zatrzymaj się i zapytaj o kierunek.

## 4. Zakończenie

Krótko dla użytkownika: zrealizowane kroki, decyzje podjęte w trakcie, commity (SHA), werdykt review i link do „Podsumowania”, co zostało. Ostatni wpis w `run.md`.

## Przerwanie i wznowienie

Stan jest w plikach: statusy w planie, „Przebieg” kroków, `run.md`. Ponowne `/relay-run` dla tego planu zaczyna od punktu 1; krok `[~]` wznawia `relay-runner` od ostatniego wpisu w „Przebieg”.
