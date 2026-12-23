---
name: relay-contract
description: Wspólny kontrakt rodziny relay (sztafeta świeżych agentów) dla zmian wieloetapowych - katalog docs/plans/{slug}/ (plan, handoffy STEP{N}, artifacts/, review/), statusy, zamykanie kroku, kontrola rozjazdu, szablony, skrypty kontroli spójności, testów i odcisku drzewa. Ładowany przez skille relay-plan, relay-step, relay-review i relay-run oraz agenta relay-runner. Samodzielnie tylko, gdy użytkownik pyta o format planu lub handoffu albo prosi o sprawdzenie spójności plików planu.
---

# relay-contract — wspólne zasady sztafety

**Relay** to sztafeta świeżych sesji: `relay-plan` tworzy plan i pierwszy handoff → `relay-step` realizuje po jednym kroku na sesję i pisze handoff następnego → `relay-review` zleca przejście scenariuszy i niezależny review, a potem zamyka plan albo dodaje kroki poprawek. Kroki i review prowadzi użytkownik albo z jednej sesji orkiestrator `relay-run`.

Ścieżki: `references/…` i `scripts/…` od katalogu tego skilla, `artifacts/…` i `review/…` od katalogu planu `docs/plans/<slug>/`, pozostałe od katalogu głównego repozytorium — z niego uruchamiaj też polecenia gita.

**Sekcje w osobnych plikach** — przeczytaj dopiero, gdy ich potrzebujesz:

| Sekcja | Plik w `references/` | Kiedy |
|---|---|---|
| Szablony | `plan-template.md`, `handoff-template.md` | piszesz plan albo handoff |
| Gałąź i commit | `commit.md` | proponujesz lub robisz commit, zakładasz gałąź |
| Pominięcie kroku | `skip-step.md` | użytkownik chce pominąć krok (`[-]`) |
| Scenariusze | `scenarios.md` | piszesz, zmieniasz albo rozliczasz scenariusze |
| Przesunięta baza | `base-sha.md` | baza inna niż „bez zmian” albo wciągnięto gałąź docelową |
| Pliki | `files.md` | nie wiesz, gdzie coś leży albo kto to pisze |

## Statusy

- **Plan** — `Status planu:` w nagłówku: `szkic` → `w toku` → `gotowy do review` → `w review` → `zakończony`. Review pośredni: `w toku` → `w review` → `w toku` (`gotowy do review`, gdy wszystkie kroki realizacyjne są zamknięte). Do `w toku` wraca też po decyzji o poprawkach, dodaniu kroku korektą i cofnięciu kroku przez kontrolę w `relay-run`. Plan `szkic` prowadzi tylko `relay-plan`; pozostałe skille zatrzymują się i do niego odsyłają.
- **Tryb** — `Tryb:` w nagłówku planu. `pełny` (także gdy linii nie ma): każdy krok w świeżej sesji. `lekki`: jeden krok realizacyjny, a plan, krok, review i poprawki prowadzi ta sama sesja. Krok nie mieści się w tej sesji → zmień na `pełny`.
- **Wpis w „Kolejność prac”** — jedyne źródło statusu kroku i review: `[ ]` zaplanowany · `[~]` w toku (najwyżej jeden) · `[x]` wykonany · `[-]` anulowany (z powodem). Zamknięty = `[x]` albo `[-]`. Cofnięcia: `[x]` → `[~]` po nieudanej kontroli w `relay-run`; `[~]` → `[ ]`, gdy korekta stawia przed nim inny krok.
- **Handoff** — `Handoff: gotowy` w nagłówku: można realizować. Ma go tylko najbliższy krok: STEP1 pisze `relay-plan`, każdy następny — krok poprzedni przy zamykaniu. Dalsze kroki nie mają jeszcze pliku. Brak pliku i `Handoff: szkic` (starszy plan albo handoff po korekcie) znaczą to samo: przy zamkniętym poprzednim kroku uzupełnia go sesja, która ten krok zaczyna; przy otwartym poprzednim i w STEP1 — zatrzymanie.

## Kolejność prac

- Kroki realizacyjne: `N.`; wstawiony między istniejące i reszta z podziału — ten sam numer, pierwsza wolna litera (z `3` → `3b`, z `3b` → `3c`). Niczego nie przenumerowuj. Review pośredni: `P1.`, `P2.`…, końcowy: `R.` — bez handoffów; ich wpisy i noty prowadzi `relay-review`.
- **`Notatki:`** we wpisie kroku bez handoffu — kotwice, wartości i ustalenia potrzebne temu krokowi, których nie ma w innych sekcjach planu. Kto pisze handoff, przenosi je do niego, a w ich miejsce wstawia link `Handoff:`.
- **Następny wpis:** pierwszy `[~]`, a jeśli go nie ma — pierwszy `[ ]`. `P*` i `R` wykonuje `relay-review`. W „Decyzje” jest wpis z `korekta: trwa` → niczego nie realizuj ani nie recenzuj; podaj `/relay-plan korekta docs/plans/<slug>/<slug>.md` (tryb subagenta: `BLOKADA`).

## Zamykanie kroku

`[x]` jest ostatnim zapisem kroku. Kolejność:

1. Weryfikacja: odhacz wykonane pozycje w handoffie; wyniki i `Pliki kroku:` w „Przebieg”.
2. Plan: Decyzje, Środowisko i pułapki, Zmiany tymczasowe, Otwarte pytania (także nowe), wpisy i `Notatki:` kolejnych kroków; po odchyleniu także „Proponowane zmiany”.
3. Handoff następnego kroku realizacyjnego, także gdy przed nim stoi `P*`: napisz go z szablonu, a istniejący uzupełnij albo zaktualizuj; wszystkie sekcje, `gotowy`. Dalszych handoffów nie pisz.
4. „Kontrola spójności”.
5. W jednym zapisie: `[x]` z notą, a gdy nie ma dalszych kroków realizacyjnych — także `Status planu: gotowy do review`. Potem jeszcze raz „Kontrola spójności”: dopiero teraz wykryje brak gotowego handoffu następnego kroku.

**Wycofanie zmian** — tylko po potwierdzeniu listy plików przez użytkownika i tylko w plikach bez innych niezacommitowanych zmian (wcześniejszych kroków, użytkownika). Plik ma takie zmiany → żadnego `git restore` ani `git checkout`: wycofuje użytkownik, a ty czekasz na potwierdzenie (tryb subagenta: `BLOKADA`).

## Stan repozytorium

**Zestaw plików** — wynik jest ten sam przed commitem i po nim:

```bash
{ git -c core.quotePath=false diff --name-only --no-renames <SHA> -- :/ ':/!docs/plans'
  git -c core.quotePath=false ls-files --others --exclude-standard --full-name -- :/ ':/!docs/plans'; } | sort -u
```

`:/` to katalog główny repozytorium: z `.` w podkatalogu lista byłaby niepełna bez ostrzeżenia. Plany leżą gdzie indziej niż w `docs/plans` → wyklucz tamten katalog, także w diffach review. Stan drzewa: `git status --short -uall`.

Handoff zapisuje stan w chwili oddania: gałąź, HEAD, datę i `Zmienione od HEAD:` — zestaw plików od tego HEAD albo „brak”.

**Rozjazd** to wyłącznie:

- bieżąca gałąź inna niż `Gałąź robocza` w nagłówku planu,
- zestaw plików od HEAD z handoffu różny od zapisanej listy,
- HEAD z handoffu nie istnieje,
- kotwica z „Pliki i symbole” bez dopisku „do utworzenia” nie istnieje i nie da się jej jednoznacznie odnaleźć.

Nie są rozjazdem: nowy commit z tymi samymi plikami; przy wznowieniu kroku — pliki opisane w jego „Przebieg” albo „Pliki i symbole”; różnice zaakceptowane przez użytkownika i zapisane w „Przebieg” tego kroku; pliki wciągnięte z gałęzi docelowej (`references/base-sha.md`). Rozjazd → opisz go i zapytaj; tryb subagenta: zawsze `BLOKADA`. Starszy plan bez tych pól → porównaj gałąź z handoffem, a pliki z `Niezacommitowane:`.

**Pliki kroku.** Zamykając krok, dopisz do „Przebieg” w jednej linii `Pliki kroku:` — zestaw plików od HEAD z jego handoffu bez tych, które były zmienione wcześniej i których krok nie dotknął, oraz pliki, które krok przywrócił do stanu z tego HEAD (widać je tylko w `git status --short -uall`). Pliki, które pojawiły się bez udziału kroku (wyniki buildu, zmiany użytkownika), wymień jako `Pliki spoza kroku:`.

**Bazowy SHA** w nagłówku planu to punkt odniesienia review. Sprawdzaj go na starcie kroku, review i przebiegu; pomiń, gdy plan nie ma pola `docelowa` albo gałąź robocza jest docelową (bez prefiksu zdalnego). Docelowa zdalna → najpierw `git fetch`; nie da się → licz na tym, co jest lokalnie:

```bash
base=$(git rev-parse <Bazowy SHA>); mb=$(git merge-base HEAD <docelowa>)
if git merge-base --is-ancestor $mb $base; then echo "bez zmian"
elif git merge-base --is-ancestor $base $mb; then echo "przesuń na $(git rev-parse --short $mb)"
else echo "zapytaj o bazę"; fi
```

Wynik inny niż „bez zmian” → `references/base-sha.md`.

## Decyzje i pytania

- **Decyzje** — rejestr `D1, D2…` w planie, z autorem `użytkownik` albo `agent`. Krok dopisuje własne jako `agent`, w granicach tego, co zmienia sam; istniejące zmienia tylko użytkownik. Wpis w „Decyzje” ma pierwszeństwo przed handoffem, który nazywa sprawę otwartą.
- **Wybrana „korekta planu”** → wpis w „Decyzje” z powodem i dopiskiem `korekta: trwa`; usuwa go `relay-plan` po zakończeniu korekty.
- **Pytanie do użytkownika** jest numerowane, z rekomendacją i skutkiem każdej opcji. ID: otwarte pytania planu `Q<n>`, pytania z kroku N `Q<N>.<n>` (np. `Q3.1`). Odpowiedź → wpis `D…` w „Decyzje”; otwarte pytanie planu zostaje z dopiskiem `→ D<n>`.
- **Krok zmienia sam, z notą:** sposób realizacji własnego kroku w ramach jego celu; wpisy, kotwice, wartości i `Notatki:` kolejnych kroków w ramach ich celu; podział własnego kroku; warunki i działania scenariusza, gdy zmieniła się tylko droga (na końcu bloku dopisz `- Zmienione w kroku N: <co>`).
- **Wymaga decyzji użytkownika:** zmiana zachowania, kontraktu publicznego albo istniejących testów; Cele, Co musi zostać zachowane, Poza zakresem, istniejące decyzje; oczekiwany wynik, wykonawca, dodanie i usunięcie scenariusza; dodanie, usunięcie, zamiana kolejności albo zmiana celu kolejnych kroków (opcja „korekta planu”, wykonuje ją `relay-plan`).
- **Otwarte pytanie planu dotyczące kroku:** ręcznie → zapytaj na starcie. Tryb subagenta → przyjmij założenie z planu i zapisz to w „Przebieg”; dotyka zachowania, kontraktu albo istniejących testów → `PYTANIE`.
- **Tryb subagenta** — krok w agencie `relay-runner`; zamiast pytać, zapisuje pytanie i oddaje je orkiestratorowi wg swojej instrukcji.

## Stan wyjściowy i kryterium ukończenia

`artifacts/baseline.md`: komendy buildu, testów i lintera, podsumowanie, istniejące porażki i liczba ostrzeżeń na `Bazowy SHA`; plan odsyła do niego linią `Stan wyjściowy:` w „Środowisko i pułapki”. Kryterium kroku, kontroli i review: **build przechodzi, brak nowych porażek testów, błędów i ostrzeżeń względem stanu wyjściowego.** Nie blokują porażki zapisane w tym pliku ani przyjęte przez użytkownika w „Decyzje”. Krok, który naprawił zapisaną porażkę, dopisuje przy niej „naprawione w kroku N”; od tej chwili liczy się jako nowa.

**Uruchomienie testów** — pełny build, testy i linter zawsze tak, z komendami przepisanymi dosłownie z „Środowisko i pułapki”:

```bash
bash "${CLAUDE_SKILL_DIR}/scripts/relay-tests.sh" docs/plans/<slug> '<build>' '<testy>' '<linter>'
```

Skrypt zapisuje wynik razem z odciskiem drzewa: krok, kontrola w `relay-run` i review `P*` nie powtarzają testów na tym samym kodzie, tylko dostają zapisany wynik. Pokazuje końcówkę logu; do całego zajrzyj, gdy nie wystarcza ona do porównania ze stanem wyjściowym. Zmieniło się coś, czego odcisk nie obejmuje (pliki ignorowane, zainstalowane zależności, baza, usługa), albo test bywa niestabilny → `--force` przed ścieżką.

## Kontrola spójności

```bash
bash "${CLAUDE_SKILL_DIR}/scripts/relay-check.sh" docs/plans/<slug>
```

Zmienna nierozwinięta → podstaw katalog tego skilla. `BŁĄD` (kod 1) popraw, zanim pójdziesz dalej; `UWAGA` oceń. Niewypełnione pola w planie i handoffach `szkic` nie są sprawdzane — po ustawieniu `w toku` uruchom kontrolę ponownie.

## Zasady wspólne

- **Samowystarczalność.** Sesja bez tej rozmowy ma zacząć pracę po przeczytaniu tylko handoffu i planu. Wiesz coś, co musiałaby odkrywać (komendę, obejście, miejsce w kodzie) → dopisz to.
- **Jedno miejsce na wiedzę.** Pułapki, decyzje i zmiany tymczasowe są w planie; handoff dodaje tylko to, co dotyczy kroku, i nie powtarza planu.
- **Kotwice.** Odnośnik do kodu: `ścieżka` → `Symbol` (klasa, metoda, funkcja, klucz); numer linii tylko jako podpowiedź („ok. l. 120”). Twierdzenie bez kotwicy oznacz „do potwierdzenia w kroku N”.
- **Nie przewiduj wyników.** Raportuj faktyczne, także porażki; niepewne wartości oznacz do weryfikacji. Datę bierz z `date +%F`.
- **Konwencje repozytorium** (`CLAUDE.md`, `AGENTS.md`, `docs/conventions/` itp.) mają pierwszeństwo przed szablonami.
- **Język** jak w istniejących dokumentach `docs/plans/` (domyślnie polski); identyfikatory kodu w backtickach.
- **Stopka handoffu** — blok od `---` i `relay-footer v2` z szablonu, skopiowany 1:1, bez tekstu pod nim. Plan ze stopkami v1 zostaje przy v1: nowy handoff dostaje stopkę z sąsiedniego. Zmiana treści = nowa wersja, także w `scripts/relay-check.sh`.
