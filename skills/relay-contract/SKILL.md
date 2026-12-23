---
name: relay-contract
description: Wspólny kontrakt rodziny relay (sztafeta świeżych agentów) dla zmian wieloetapowych - katalog docs/plans/{slug}/ (plan, handoffy STEP{N}, artifacts/, review/), statusy, scenariusze, zamykanie kroku, kontrola rozjazdu, stopka handoffu, szablony, skrypt kontroli spójności. Ładowany przez skille relay-plan, relay-step, relay-review i relay-run oraz agenta relay-runner. Samodzielnie tylko, gdy użytkownik pyta o format planu lub handoffu albo prosi o sprawdzenie spójności plików planu.
---

# relay-contract — wspólne zasady sztafety

**Relay** to sztafeta świeżych sesji: `relay-plan` tworzy plan i handoffy → `relay-step` realizuje po jednym kroku na sesję → `relay-review` zleca przejście scenariuszy i niezależny review, a potem zamyka plan albo dodaje kroki poprawek. Kroki i review prowadzi użytkownik albo z jednej sesji orkiestrator `relay-run`.

Ścieżki: `references/…` i `scripts/…` od katalogu tego skilla, `artifacts/…` i `review/…` od katalogu planu `docs/plans/<slug>/`, pozostałe od katalogu głównego repozytorium — z niego uruchamiaj też polecenia gita.

## Statusy

- **Plan** — `Status planu:` w nagłówku: `szkic` → `w toku` → `gotowy do review` → `w review` → `zakończony`. Review pośredni: `w toku` → `w review` → `w toku` (`gotowy do review`, gdy wszystkie kroki realizacyjne są zamknięte). Do `w toku` wraca też po decyzji o poprawkach, dodaniu kroku korektą i cofnięciu kroku przez kontrolę w `relay-run`. Plan `szkic` prowadzi tylko `relay-plan`; pozostałe skille zatrzymują się i do niego odsyłają.
- **Wpis w „Kolejność prac”** — jedyne źródło statusu kroku i review: `[ ]` zaplanowany · `[~]` w toku (najwyżej jeden) · `[x]` wykonany · `[-]` anulowany (z powodem). Zamknięty = `[x]` albo `[-]`. Cofnięcia: `[x]` → `[~]` po nieudanej kontroli w `relay-run`; `[~]` → `[ ]`, gdy korekta stawia przed nim inny krok.
- **Handoff** — `Handoff:` w nagłówku: `szkic` albo `gotowy` (można realizować). Szkic przy zamkniętym poprzednim kroku uzupełnia sesja, która ten krok zaczyna; przy otwartym poprzednim i w STEP1 — zatrzymanie.

## Kolejność prac

- Kroki realizacyjne: `N.`; wstawiony między istniejące i reszta z podziału — ten sam numer, pierwsza wolna litera (z `3` → `3b`, z `3b` → `3c`). Niczego nie przenumerowuj. Review pośredni: `P1.`, `P2.`…, końcowy: `R.` — bez handoffów.
- **Następny wpis:** pierwszy `[~]`, a jeśli go nie ma — pierwszy `[ ]`. `P*` i `R` wykonuje `relay-review`. W „Decyzje” jest wpis z `korekta: trwa` → niczego nie realizuj ani nie recenzuj; podaj `/relay-plan korekta docs/plans/<slug>/<slug>.md` (tryb subagenta: `BLOKADA`).
- **Wpis review:** `[ ]` → `[~]` (runda trwa albo czeka na decyzje) → `[x]`; po decyzji o poprawkach, korekcie albo kolejnej rundzie wraca do `[ ]`. `P*`, po którym nie ma już kroków → `[-]`. Kroki poprawek wstaw bezpośrednio przed nim: przed `P*` z literą, przed `R` z kolejnym numerem. Po nich ten sam wpis idzie jako kolejna runda.
- **Nota review**, osobna linia na rundę: na starcie `Runda K: trwa; drzewo: <odcisk>` (przy podziale dalej `; części: A, B: <ścieżki>…`), po zapisaniu raportu `Runda K: [raport](review/review_r{K}.md), [scenariusze](review/scenarios_r{K}.md), drzewo: <odcisk>, werdykt: …, decyzje: oczekują | D7–D9 | brak` (link do scenariuszy, gdy je przechodzono; gdy czeka na użytkownika, na końcu `, scenariusze użytkownika: oczekują`). `K` jest wspólne dla całego planu: najwyższy numer z `review/review_r*.md` + 1. Zamykany `P*` dostaje też `HEAD po review:` — SHA z pola „Zakres” raportu, `brak — niezacommitowane zmiany` (pliki poza katalogiem planów) albo `brak — obszar bez review`.

## Scenariusze

Scenariusz `S<n>` („Weryfikacja” planu) to zachowanie widoczne z zewnątrz: warunki, działania, oczekiwany wynik. Jest metodą sprawdzenia celu albo warunku do zachowania, więc nie powtarza ich treści. Numeru nie używaj ponownie.

- **Wykonawca:** `agent`, gdy istnieje jakikolwiek sposób sprawdzenia; `użytkownik (powód: …)` tylko dla fizycznego urządzenia, konta lub dostępu, którego agent nie ma, oceny wymagającej człowieka i nieodwracalnego działania na prawdziwych danych. „Trudne do zautomatyzowania” nie jest powodem.
- **Kiedy:** w rundzie review, przez agenta `relay-verifier`: w `R` wszystkie, w `P*` tylko wymienione we wpisie. Sprawdzenie przez krok, który pisał kod, się nie liczy.
- **Wynik:** `działa`, `nie działa`, `niesprawdzony` albo `oczekuje` (na użytkownika) — ważny tylko dla odcisku drzewa, na którym powstał. `R` zamyka się, gdy każdy scenariusz ma `działa` albo dopisek `→ D<n>`.

## Zamykanie kroku

`[x]` jest ostatnim zapisem kroku. Kolejność:

1. Weryfikacja: odhacz wykonane pozycje w handoffie; wyniki i `Pliki kroku:` w „Przebieg”.
2. Plan: Decyzje, Środowisko i pułapki, Zmiany tymczasowe, Otwarte pytania (także nowe), opisy kolejnych kroków; po odchyleniu także „Proponowane zmiany”.
3. Handoff następnego kroku realizacyjnego: uzupełnij wszystkie sekcje szablonu i ustaw `gotowy`, a już `gotowy` zaktualizuj — także gdy przed nim stoi `P*`.
4. „Kontrola spójności”.
5. W jednym zapisie: `[x]` z notą, a gdy nie ma dalszych kroków realizacyjnych — także `Status planu: gotowy do review`. Potem jeszcze raz „Kontrola spójności”: dopiero teraz wykryje nieuzupełniony handoff następnego kroku.

**Pominięcie kroku** (`[-]` z powodem): użytkownik decyduje, co z jego częściowymi zmianami — zostawić czy wycofać; zapisz to w „Decyzje”, a pozostawione pliki w jego „Przebieg” jako `Pliki kroku:`. Był to ostatni krok realizacyjny → ustaw `Status planu: gotowy do review`.

**Wycofanie zmian** — tylko po potwierdzeniu listy plików przez użytkownika i tylko w plikach bez innych niezacommitowanych zmian (wcześniejszych kroków, użytkownika). Plik ma takie zmiany → żadnego `git restore` ani `git checkout`: wycofuje użytkownik, a ty czekasz na potwierdzenie (tryb subagenta: `BLOKADA`).

## Stan repozytorium

**Zestaw plików** — wynik jest ten sam przed commitem i po nim:

```bash
{ git -c core.quotePath=false diff --name-only --no-renames <SHA> -- . ':!docs/plans'
  git -c core.quotePath=false ls-files --others --exclude-standard -- . ':!docs/plans'; } | sort -u
```

Plany leżą gdzie indziej niż w `docs/plans` → wyklucz tamten katalog, także w diffach review. Stan drzewa: `git status --short -uall`.

Handoff zapisuje stan w chwili oddania: gałąź, HEAD, datę i `Zmienione od HEAD:` — zestaw plików od tego HEAD albo „brak”.

**Rozjazd** to wyłącznie:

- bieżąca gałąź inna niż `Gałąź robocza` w nagłówku planu,
- zestaw plików od HEAD z handoffu różny od zapisanej listy,
- HEAD z handoffu nie istnieje,
- kotwica z „Pliki i symbole” bez dopisku „do utworzenia” nie istnieje i nie da się jej jednoznacznie odnaleźć.

Nie są rozjazdem: nowy commit z tymi samymi plikami; przy wznowieniu kroku — pliki opisane w jego „Przebieg” albo „Pliki i symbole”; różnice zaakceptowane przez użytkownika i zapisane w „Przebieg” tego kroku; po wciągnięciu gałęzi docelowej (gdy robocza jest inna) pliki z niej: `git -c core.quotePath=false diff --name-only --no-renames $(git merge-base <HEAD z handoffu> <docelowa>) $(git merge-base HEAD <docelowa>)` — sprawdź wtedy kotwice kroku jeszcze raz. Rozjazd → opisz go i zapytaj; tryb subagenta: zawsze `BLOKADA`. Starszy plan bez tych pól → porównaj gałąź z handoffem, a pliki z `Niezacommitowane:`.

**Pliki kroku.** Zamykając krok, dopisz do „Przebieg” w jednej linii `Pliki kroku:` — zestaw plików od HEAD z jego handoffu bez tych, które były zmienione wcześniej i których krok nie dotknął, oraz pliki, które krok przywrócił do stanu z tego HEAD (widać je tylko w `git status --short -uall`). Pliki, które pojawiły się bez udziału kroku (wyniki buildu, zmiany użytkownika), wymień jako `Pliki spoza kroku:`.

**Bazowy SHA** w nagłówku planu to punkt odniesienia review. Sprawdzaj go na starcie kroku, review i przebiegu; pomiń, gdy plan nie ma pola `docelowa` albo gałąź robocza jest docelową (bez prefiksu zdalnego). Docelowa zdalna → najpierw `git fetch`; nie da się → licz na tym, co jest lokalnie:

```bash
base=$(git rev-parse <Bazowy SHA>); mb=$(git merge-base HEAD <docelowa>)
if git merge-base --is-ancestor $mb $base; then echo "bez zmian"
elif git merge-base --is-ancestor $base $mb; then echo "przesuń na $(git rev-parse --short $mb)"
else echo "zapytaj o bazę"; fi
```

- „przesuń” → `Bazowy SHA: <nowy> (<data>; wcześniej <stary>)`. Porażki nowej bazy ustal testami na niej w tymczasowym `git worktree` poza repozytorium i dopisz do `artifacts/baseline.md`; nie da się → dopisz „nieustalone po przesunięciu bazy”. Wyjątek: `git log --oneline $base..$mb` zawiera zmiany tego planu (gałąź scalono do docelowej) → nie przesuwaj, zapytaj o bazę.
- „zapytaj” → odpowiedź zapisz w „Decyzje”; o to samo `$mb` nie pytaj ponownie.

## Decyzje i pytania

- **Decyzje** — rejestr `D1, D2…` w planie, z autorem `użytkownik` albo `agent`. Krok dopisuje własne jako `agent`, w granicach tego, co zmienia sam; istniejące zmienia tylko użytkownik. Wpis w „Decyzje” ma pierwszeństwo przed handoffem, który nazywa sprawę otwartą.
- **Wybrana „korekta planu”** → wpis w „Decyzje” z powodem i dopiskiem `korekta: trwa`; usuwa go `relay-plan` po zakończeniu korekty.
- **Pytanie do użytkownika** jest numerowane, z rekomendacją i skutkiem każdej opcji. ID: otwarte pytania planu `Q<n>`, pytania z kroku N `Q<N>.<n>` (np. `Q3.1`). Odpowiedź → wpis `D…` w „Decyzje”; otwarte pytanie planu zostaje z dopiskiem `→ D<n>`.
- **Krok zmienia sam, z notą:** sposób realizacji własnego kroku w ramach jego celu; kotwice, wartości, szczegóły i opisy kolejnych kroków w ramach ich celu; podział własnego kroku; warunki i działania scenariusza, gdy zmieniła się tylko droga (na końcu bloku dopisz `- Zmienione w kroku N: <co>`).
- **Wymaga decyzji użytkownika:** zmiana zachowania, kontraktu publicznego albo istniejących testów; Cele, Co musi zostać zachowane, Poza zakresem, istniejące decyzje; oczekiwany wynik, wykonawca, dodanie i usunięcie scenariusza; dodanie, usunięcie, zamiana kolejności albo zmiana celu kolejnych kroków (opcja „korekta planu”, wykonuje ją `relay-plan`).
- **Otwarte pytanie planu dotyczące kroku:** ręcznie → zapytaj na starcie. Tryb subagenta → przyjmij założenie z planu i zapisz to w „Przebieg”; dotyka zachowania, kontraktu albo istniejących testów → `PYTANIE`.
- **Tryb subagenta** (krok uruchomiony przez `relay-run`): zamiast pytać zapisz pytanie i stan pracy w „Przebieg” i zwróć „Wynik kroku”; tam też wyjątek, gdy krok nie mógł się zacząć.

## Stan wyjściowy i kryterium ukończenia

`artifacts/baseline.md`: komendy buildu, testów i lintera, podsumowanie, istniejące porażki i liczba ostrzeżeń na `Bazowy SHA`; plan odsyła do niego linią `Stan wyjściowy:` w „Środowisko i pułapki”. Kryterium kroku, kontroli i review: **build przechodzi, brak nowych porażek testów, błędów i ostrzeżeń względem stanu wyjściowego.** Nie blokują porażki zapisane w tym pliku ani przyjęte przez użytkownika w „Decyzje”. Krok, który naprawił zapisaną porażkę, dopisuje przy niej „naprawione w kroku N”; od tej chwili liczy się jako nowa.

## Gałąź i commit

- Commit tylko na prośbę użytkownika, w formacie repozytorium. Ręcznie: na koniec planowania, kroku i review zaproponuj komunikat i zapytaj; następna sesja rusza w innym klonie albo w chmurze → przypomnij, że potrzebny jest też push. W `relay-run`: wg polityki ustalonej na starcie, commituje orkiestrator.
- Commity kroków nie trafiają na gałąź docelową bez wyraźnej zgody. Bieżąca gałąź jest docelowa → zaproponuj nową: `relay/<slug>` albo nazwę wg konwencji repozytorium; po utworzeniu zaktualizuj `Gałąź robocza` w planie.
- Lista do commita: `Pliki kroku:` tego kroku i wcześniejszych jeszcze niezacommitowanych — tylko te, które pokazuje `git status --short -uall`; sprawdź to jeszcze raz po `git reset` i skreśl ścieżki, których już nie pokazuje. Zawsze ze ścieżkami, bo w indeksie mogą być pliki użytkownika, a bez `reset` usunięcie lub przeniesienie będące już w indeksie przerywa `git add`:

  ```bash
  git reset -q -- <lista> docs/plans/<slug>
  git add -A -- <lista> docs/plans/<slug>
  git commit -m "<komunikat>" -- <lista> docs/plans/<slug>
  ```

- Sekrety, duże lub binarne pliki, wyniki buildu → nie dodawaj, zapytaj; plik z katalogu planu wyklucz też w commicie: `':!<plik>'` (w `artifacts/` zamiast dużego pliku zostaw ścieżkę i opis).

## Wynik kroku (tryb subagenta)

Subagent kroku zwraca wyłącznie ten blok, najwyżej 40 linii; szczegóły są w „Przebieg”:

```markdown
## Wynik kroku
Status: WYKONANY | CZĘŚCIOWY | PYTANIE | BLOKADA | REVIEW
Krok: <N> — <tytuł> (`<slug>.STEP<N>.md`)
Zrobione: <1–3 zdania; przy PYTANIE i BLOKADA — do którego miejsca>
Weryfikacja: <komenda → wynik; niezweryfikowane — dlaczego | brak>
Odchylenia: <lista z odsyłaczem do „Przebieg” | brak>
Zmiana założeń kolejnych kroków: <co poprawiono w planie i szkicach | brak>
Pytania:
- Q<N>.1: <pytanie> — <kontekst w jednym zdaniu>
  - A) <opcja> — <skutek> (rekomendowana)
  - B) <opcja> — <skutek>
Następny: <`<slug>.STEP<M>.md` | review | brak>
Commit: <proponowany komunikat w formacie repozytorium | brak zmian>
```

- `WYKONANY` — krok zamknięty wg „Zamykanie kroku”.
- `CZĘŚCIOWY` — krok zawężony do zrobionej części i zamknięty, reszta jako nowy krok z kolejną literą i gotowym handoffem.
- `PYTANIE` — potrzebna decyzja: zakres, zachowanie, kontrakt, testy, wybór bazy, korekta planu. Krok zostaje `[~]`.
- `BLOKADA` — bez działania użytkownika nie da się iść dalej: rozjazd, weryfikacja ręczna, brak dostępu, czerwony build bez rozwiązania w zakresie kroku. W „Pytania” — co ma zrobić użytkownik i jaki wynik podać. Krok zostaje `[~]`, chyba że nie mógł się zacząć (np. plan albo STEP1 `szkic`, wcześniejszy krok otwarty) — wtedy bez `[~]` i bez wpisu.
- `REVIEW` — następny wpis to `P*` albo `R`; nic nie zrobiono.

## Kontrola spójności

```bash
bash "${CLAUDE_SKILL_DIR}/scripts/relay-check.sh" docs/plans/<slug>
```

Zmienna nierozwinięta → podstaw katalog tego skilla. `BŁĄD` (kod 1) popraw, zanim pójdziesz dalej; `UWAGA` oceń. Niewypełnione pola w planie i handoffach `szkic` nie są sprawdzane — po ustawieniu `w toku` uruchom kontrolę ponownie.

## Pliki

| Ścieżka w `docs/plans/<slug>/` | Rola | Kto pisze |
|---|---|---|
| `<slug>.md` | plan; na końcu podsumowanie | `relay-plan`, potem każdy krok i review |
| `<slug>.STEP{N}.md` | handoff kroku N i jego „Przebieg” | szkic i STEP1: `relay-plan`; uzupełnia poprzedni krok; „Przebieg”: krok N |
| `artifacts/` | logi, pomiary, zrzuty: wyjściowe bez sufiksu, po kroku N z `_step{N}` | każdy krok |
| `artifacts/baseline.md` | stan wyjściowy buildu i testów | `relay-plan`, krok 1 (gdy nieustalony); po przesunięciu bazy krok, review albo `relay-run` |
| `artifacts/run.md` | dziennik orkiestratora, `Stan przebiegu:` | `relay-run` |
| `artifacts/scenarios_r{K}/` | dowody scenariuszy z rundy K: tekst idzie do commita, zrzuty zostają lokalnie (`.gitignore` w katalogu) | `relay-verifier` |
| `review/plan_check.md` | kontrola planu przed startem | `relay-plan`, `relay-review` |
| `review/review_r{K}.md` | raport rundy K; przy podziale zestawienie części `review_r{K}_A.md`, `_B.md`… | `relay-review` |
| `review/scenarios_r{K}.md` | wyniki scenariuszy z rundy K i instrukcje dla użytkownika | `relay-verifier`; wyniki użytkownika i `→ D<n>`: `relay-review` |

- `docs/plans/` jest domyślny; konwencje repozytorium mogą wskazać inny katalog. `<slug>`: kebab-case, obszar + cel, np. `orders-sync-retry`.
- Linki między plikami planu są względne; do innego planu: `../<inny-slug>/<inny-slug>.md`.

## Zasady wspólne

- **Samowystarczalność.** Sesja bez tej rozmowy ma zacząć pracę po przeczytaniu tylko handoffu i planu. Wiesz coś, co musiałaby odkrywać (komendę, obejście, miejsce w kodzie) → dopisz to.
- **Jedno miejsce na wiedzę.** Pułapki, decyzje i zmiany tymczasowe są w planie; handoff dodaje tylko to, co dotyczy kroku.
- **Kotwice.** Odnośnik do kodu: `ścieżka` → `Symbol` (klasa, metoda, funkcja, klucz); numer linii tylko jako podpowiedź („ok. l. 120”). Twierdzenie bez kotwicy oznacz „do potwierdzenia w kroku N”.
- **Nie przewiduj wyników.** Raportuj faktyczne, także porażki; niepewne wartości oznacz do weryfikacji. Datę bierz z `date +%F`.
- **Konwencje repozytorium** (`CLAUDE.md`, `AGENTS.md`, `docs/conventions/` itp.) mają pierwszeństwo przed szablonami.
- **Język** jak w istniejących dokumentach `docs/plans/` (domyślnie polski); identyfikatory kodu w backtickach.

## Stopka handoffu

Każdy handoff kończy się blokiem od `---` i `relay-footer v2` z `references/handoff-template.md`, skopiowanym 1:1 — bez parafrazy, skrótów i tekstu pod nim. Plan ze stopkami v1 zostaje przy v1: nowy handoff dostaje stopkę z sąsiedniego. Zmiana treści = nowa wersja, także w `scripts/relay-check.sh`.
