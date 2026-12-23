---
name: relay-contract
description: Wspólny kontrakt rodziny relay (sztafeta świeżych agentów) dla zmian wieloetapowych - katalog docs/plans/{slug}/ (plan, handoffy STEP{N}, artifacts/, review/), statusy, zamykanie kroku, kontrola rozjazdu, stopka handoffu, szablony, skrypt kontroli spójności. Ładowany przez skille relay-plan, relay-step, relay-review i relay-run oraz agenta relay-runner. Samodzielnie tylko, gdy użytkownik pyta o format planu lub handoffu albo prosi o sprawdzenie spójności plików planu.
---

# relay-contract — wspólne zasady sztafety

**Relay** to sztafeta świeżych sesji: `relay-plan` tworzy plan i handoffy → `relay-step` realizuje po jednym kroku na sesję → `relay-review` zleca niezależny review i zamyka plan albo dodaje kroki poprawek. Kroki i review prowadzi użytkownik albo z jednej sesji orkiestrator `relay-run`.

Ścieżki: `references/…` i `scripts/…` od katalogu tego skilla, `artifacts/…` i `review/…` od katalogu planu `docs/plans/<slug>/`, pozostałe od katalogu głównego repozytorium — z niego uruchamiaj też polecenia gita.

## Statusy

- **Plan** — `Status planu:` w nagłówku: `szkic` → `w toku` → `gotowy do review` → `w review` → `zakończony`. Review pośredni: `w toku` → `w review` → `w toku` (`gotowy do review`, gdy wszystkie kroki realizacyjne są zamknięte). Do `w toku` wraca też po decyzji o poprawkach, dodaniu kroku korektą i cofnięciu kroku przez kontrolę w `relay-run`. Plan `szkic` prowadzi tylko `relay-plan`; pozostałe skille zatrzymują się i do niego odsyłają.
- **Wpis w „Kolejność prac”** — jedyne źródło statusu kroku i review: `[ ]` zaplanowany · `[~]` w toku (najwyżej jeden) · `[x]` wykonany · `[-]` anulowany (z powodem). Zamknięty = `[x]` albo `[-]`. Cofnięcia: `[x]` → `[~]` po nieudanej kontroli w `relay-run`; `[~]` → `[ ]`, gdy korekta stawia przed nim inny krok.
- **Handoff** — `Handoff:` w nagłówku: `szkic` albo `gotowy` (można realizować). Szkic przy zamkniętym poprzednim kroku uzupełnia sesja, która ten krok zaczyna; przy otwartym poprzednim i w STEP1 — zatrzymanie.

## Kolejność prac

- Kroki realizacyjne: `N.`; wstawiony między istniejące i reszta z podziału — ten sam numer, pierwsza wolna litera (z `3` → `3b`, z `3b` → `3c`). Niczego nie przenumerowuj. Review pośredni: `P1.`, `P2.`…, końcowy: `R.` — bez handoffów.
- **Następny wpis:** pierwszy `[~]`, a jeśli go nie ma — pierwszy `[ ]`. `P*` i `R` wykonuje `relay-review`.
- **Wpis review:** `[ ]` → `[~]` (runda trwa albo czeka na decyzje) → `[x]`; po decyzji o poprawkach, korekcie albo kolejnej rundzie wraca do `[ ]`. `P*`, po którym nie ma już kroków → `[-]`. Kroki poprawek wstaw bezpośrednio przed nim: przed `P*` z literą, przed `R` z kolejnym numerem. Po nich ten sam wpis idzie jako kolejna runda.
- **Nota review**, osobna linia na rundę: na starcie `Runda K: trwa` (przy podziale `Runda K: trwa; części: A, B: <ścieżki>…`), po zapisaniu raportu `Runda K: [raport](review/review_r{K}.md), werdykt: …, decyzje: oczekują | D7–D9 | brak`. `K` jest wspólne dla całego planu: najwyższy numer z `review/review_r*.md` + 1. Zamykany `P*` dostaje też `HEAD po review:` — SHA z pola „Zakres” raportu, `brak — niezacommitowane zmiany` (pliki poza katalogiem planów) albo `brak — obszar bez review`.

## Zamykanie kroku

`[x]` jest ostatnim zapisem kroku. Kolejność:

1. Weryfikacja; wyniki i `Pliki kroku:` w „Przebieg”.
2. Plan: Decyzje, Środowisko i pułapki, Zmiany tymczasowe, Otwarte pytania, opisy kolejnych kroków.
3. Handoff następnego kroku realizacyjnego: uzupełnij wszystkie sekcje szablonu i ustaw `gotowy`, a już `gotowy` zaktualizuj — także gdy przed nim stoi `P*`.
4. „Kontrola spójności”.
5. W jednym zapisie: `[x]` z notą, a gdy nie ma dalszych kroków realizacyjnych — także `Status planu: gotowy do review`.

**Pominięcie kroku** (`[-]` z powodem): użytkownik decyduje, co z jego częściowymi zmianami — zostawić czy wycofać; zapisz to w „Decyzje”, a pozostawione pliki w jego „Przebieg” jako `Pliki kroku:`. Był to ostatni krok realizacyjny → ustaw `Status planu: gotowy do review`.

## Stan repozytorium

**Zestaw plików** — wynik jest ten sam przed commitem i po nim:

```bash
{ git diff --name-only --no-renames <SHA> -- . ':!docs/plans'; git ls-files --others --exclude-standard -- . ':!docs/plans'; } | sort -u
```

Plany leżą gdzie indziej niż w `docs/plans` → wyklucz tamten katalog, także w diffach review. Stan drzewa: `git status --short -uall`.

Handoff zapisuje stan w chwili oddania: gałąź, HEAD, datę i `Zmienione od HEAD:` — zestaw plików od tego HEAD albo „brak”.

**Rozjazd** to wyłącznie:

- bieżąca gałąź inna niż `Gałąź robocza` w nagłówku planu,
- zestaw plików od HEAD z handoffu różny od zapisanej listy,
- HEAD z handoffu nie istnieje,
- kotwica z „Pliki i symbole” nie istnieje i nie da się jej jednoznacznie odnaleźć.

Nie są rozjazdem: nowy commit z tymi samymi plikami; przy wznowieniu kroku — pliki opisane w jego „Przebieg” albo „Pliki i symbole”; różnice zaakceptowane przez użytkownika i zapisane w „Przebieg” tego kroku; po przesunięciu bazy pliki z `git diff --name-only <stary SHA> <nowy SHA>` (sprawdź wtedy kotwice kroku jeszcze raz). Rozjazd → opisz go i zapytaj; tryb subagenta: zawsze `BLOKADA`. Starszy plan bez tych pól → porównaj gałąź z handoffem, a pliki z `Niezacommitowane:`.

**Pliki kroku.** Zamykając krok, dopisz do „Przebieg” w jednej linii `Pliki kroku:` — zestaw plików od HEAD z jego handoffu bez tych, które były zmienione wcześniej i których krok nie dotknął, oraz pliki, które krok przywrócił do stanu z tego HEAD (widać je tylko w `git status --short -uall`). Pliki, które pojawiły się bez udziału kroku (wyniki buildu, zmiany użytkownika), wymień jako `Pliki spoza kroku:`.

**Bazowy SHA** w nagłówku planu to punkt odniesienia review. Sprawdzaj go na starcie kroku, review i przebiegu; pomiń, gdy plan nie ma pola `docelowa` albo gałąź robocza jest docelową (bez prefiksu zdalnego):

```bash
base=$(git rev-parse <Bazowy SHA>); mb=$(git merge-base HEAD <docelowa>)
if git merge-base --is-ancestor $mb $base; then echo "bez zmian"
elif git merge-base --is-ancestor $base $mb; then echo "przesuń na $(git rev-parse --short $mb)"
else echo "zapytaj o bazę"; fi
```

- „przesuń” → `Bazowy SHA: <nowy> (<data>; wcześniej <stary>)`. Porażki nowej bazy ustal testami na niej w tymczasowym `git worktree` poza repozytorium i dopisz do `artifacts/baseline.md`; nie da się → dopisz „nieustalone po przesunięciu bazy”. Wyjątek: `git log --oneline $base..$mb` zawiera zmiany tego planu (gałąź scalono do docelowej) → nie przesuwaj, zapytaj o bazę.
- „zapytaj” → odpowiedź zapisz w „Decyzje”; o to samo `$mb` nie pytaj ponownie.

## Decyzje i pytania

- **Decyzje użytkownika** (rejestr `D1, D2…` w planie) zmienia tylko użytkownik.
- **Pytanie do użytkownika** jest numerowane, z rekomendacją i skutkiem każdej opcji. ID: otwarte pytania planu `Q<n>`, pytania z kroku N `Q<N>.<n>` (np. `Q3.1`). Odpowiedź → wpis `D…` w „Decyzje”; otwarte pytanie planu zostaje z dopiskiem `→ D<n>`.
- **Krok zmienia sam, z notą:** kotwice, wartości, szczegóły i opisy kolejnych kroków w ramach ich celu; podział własnego kroku.
- **Wymaga decyzji użytkownika:** zmiana zachowania, kontraktu publicznego albo istniejących testów; Cele, Co musi zostać zachowane, Poza zakresem, istniejące decyzje; dodanie, usunięcie, zamiana kolejności albo zmiana celu kolejnych kroków (opcja „korekta planu”, wykonuje ją `relay-plan`).
- **Otwarte pytanie planu dotyczące kroku:** ręcznie → zapytaj na starcie. Tryb subagenta → przyjmij założenie z planu i zapisz to w „Przebieg”; dotyka zachowania, kontraktu albo istniejących testów → `PYTANIE`.
- **Tryb subagenta** (krok uruchomiony przez `relay-run`): zamiast pytać zapisz pytanie i stan pracy w „Przebieg” i zwróć „Wynik kroku”; tam też wyjątek, gdy krok nie mógł się zacząć.

## Stan wyjściowy i kryterium ukończenia

`artifacts/baseline.md`: komendy buildu, testów i lintera, podsumowanie, istniejące porażki i liczba ostrzeżeń na `Bazowy SHA`; plan odsyła do niego linią `Stan wyjściowy:` w „Środowisko i pułapki”. Kryterium kroku, kontroli i review: **build przechodzi, brak nowych porażek testów, błędów i ostrzeżeń względem stanu wyjściowego.** Nie blokują porażki zapisane w tym pliku ani przyjęte przez użytkownika w „Decyzje”.

## Gałąź i commit

- Commit tylko na prośbę użytkownika, w formacie repozytorium. Ręcznie: na koniec kroku zaproponuj komunikat i zapytaj. W `relay-run`: wg polityki ustalonej na starcie, commituje orkiestrator.
- Commity kroków nie trafiają na gałąź docelową bez wyraźnej zgody. Bieżąca gałąź jest docelowa → zaproponuj nową: `relay/<slug>` albo nazwę wg konwencji repozytorium; po utworzeniu zaktualizuj `Gałąź robocza` w planie.
- Dodawaj tylko `Pliki kroku:` i katalog planu, nigdy samo `git add -A`. Sekrety, duże lub binarne pliki, wyniki buildu → nie dodawaj, zapytaj (w `artifacts/` zamiast dużego pliku zostaw ścieżkę i opis).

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
| `review/plan_check.md` | kontrola planu przed startem | `relay-plan`, `relay-review` |
| `review/review_r{K}.md` | raport rundy K; przy podziale zestawienie części `review_r{K}_A.md`, `_B.md`… | `relay-review` |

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

Każdy handoff kończy się tym blokiem, skopiowanym 1:1 — bez parafrazy, skrótów i tekstu pod nim:

```markdown
---
<!-- relay-footer v2 — kopiuj 1:1, nie edytuj -->
> **Jak realizować ten plik:** skill `relay-step`. Gdyby był niedostępny: realizuj tylko
> zakres kroku; odchylenia zapisuj w „Przebieg”; zmiana zachowania, kontraktu albo istniejących
> testów — najpierw decyzja użytkownika; weryfikuj uruchomieniem, nie deklaracją. Na koniec
> zaktualizuj plan i uzupełnij handoff kolejnego kroku (z tą stopką), a jako ostatni zapis
> oznacz krok `[x]`; po ostatnim kroku ustaw też `Status planu: gotowy do review`.
```

Plan ze stopkami v1 zostaje przy v1 — nowy handoff dostaje stopkę z sąsiedniego. Zmiana treści = nowa wersja, także w `references/handoff-template.md` i `scripts/relay-check.sh`.

## Kto czego używa

Zmiana nazwy sekcji, statusu, ścieżki albo stopki tutaj wymaga przejrzenia szablonów w `references/`, skryptu, skilli `relay-plan`, `relay-step`, `relay-review`, `relay-run` oraz agentów `relay-runner` (krok w trybie subagenta), `relay-plan-reviewer` (kontrola planu przed startem) i `relay-reviewer` (review diffu).
