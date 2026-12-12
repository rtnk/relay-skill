---
name: relay-contract
description: Wspólny kontrakt rodziny relay (sztafeta świeżych agentów - plan → handoffy → review) dla zmian wieloetapowych - katalog docs/plans/{slug}/ (plan, handoffy STEP{N}, artifacts/, review/), statusy, stopka handoffu, kotwice do kodu, szablony. Ładowany przez skille relay-plan, relay-step, relay-review i relay-run oraz agenta relay-runner. Samodzielnie tylko, gdy użytkownik pyta o format planu lub handoffu albo prosi o sprawdzenie spójności plików planu.
---

# relay-contract — wspólne zasady sztafety

**Relay** to sztafeta: plan wyznacza trasę, każda świeża sesja biegnie jeden odcinek (krok), handoff jest pałeczką, a review — metą.

Jedno źródło prawdy dla skilli `relay-plan`, `relay-step`, `relay-review`, `relay-run` i agentów `relay-runner`, `relay-reviewer`. Zmiana nazwy sekcji, statusu, ścieżki albo stopki tutaj wymaga przejrzenia pozostałych (lista w „Kto czego używa”).

Ścieżki `references/…` liczone są od katalogu tego skilla; `docs/…` od katalogu głównego repozytorium.

## Przepływ

1. `relay-plan` — analiza, plan, handoffy (STEP1 gotowy, kolejne jako szkice).
2. `relay-step` — każdy krok w świeżej sesji; na koniec aktualizacja planu i uzupełnienie handoffu następnego kroku.
3. `relay-review` — niezależny review w subagencie `relay-reviewer`, decyzja użytkownika, podsumowanie. Znaleziska mogą dodać kroki poprawek i kolejną rundę review.

Kroki 2–3 można prowadzić ręcznie (każdy krok w nowej sesji) albo z jednej sesji przez orkiestrator `relay-run`: każdy krok realizuje subagent `relay-runner` (skill `relay-step` w trybie subagenta), review idzie wg `relay-review`, a pytania o decyzje orkiestrator zadaje użytkownikowi.

## Pliki

Wszystko, co dotyczy jednego planu, jest w jego katalogu:

```
docs/plans/<slug>/
├── <slug>.md            plan
├── <slug>.STEP1.md      handoffy kroków
├── <slug>.STEP2.md
├── artifacts/           logi, wyniki pomiarów, zrzuty, raporty narzędzi
│   └── run.md           dziennik orkiestratora (tylko przy relay-run)
└── review/              raporty review: review_r1.md, review_r2.md…
```

| Ścieżka w `docs/plans/<slug>/` | Rola | Kto pisze |
|---|---|---|
| `<slug>.md` | plan: cele, diagnoza, decyzje, weryfikacja, kolejność prac; na końcu podsumowanie | `relay-plan`; aktualizuje każdy krok i review |
| `<slug>.STEP{N}.md` | handoff kroku N i jego „Przebieg” | szkic: `relay-plan`; gotowy: sesja kroku N−1 (STEP1: `relay-plan`); „Przebieg”: sesja kroku N |
| `artifacts/` | artefakty kroków: wyjściowe bez sufiksu, po kroku N z sufiksem `_step{N}` | każdy krok |
| `artifacts/run.md` | dziennik orkiestratora: ustawienia przebiegu, wyniki kroków, pytania i odpowiedzi, commity | `relay-run` |
| `review/review_r{K}.md` | raport K-tej rundy review, zapisany bez zmian | `relay-review` |

- Linki między plikami planu są względne: `<slug>.STEP2.md`, `artifacts/…`, `review/…`; do innego planu: `../<inny-slug>/<inny-slug>.md`.
- Nazwy plików zachowują slug, żeby karty edytora i wyniki wyszukiwania były jednoznaczne.
- `artifacts/` i `review/` tworzy `relay-plan`. Git nie przechowuje pustych katalogów — w repozytorium pojawią się razem z pierwszym plikiem.
- `docs/plans/` to katalog domyślny — jeśli konwencje repozytorium wskazują inny, użyj go.
- `<slug>`: kebab-case, obszar + cel, np. `orders-sync-retry`. Przed utworzeniem sprawdź `ls docs/plans/`.
- Krok wstawiony między istniejące dostaje literę (`3b`, `3c`) — istniejących plików nie przenumerowuj. Kroki dopisane po review dostają kolejne numery.
- Dużych plików binarnych (nagrania, zrzuty pamięci) nie commituj — zapisz w `artifacts/` ścieżkę i opis albo użyj LFS, jeśli repozytorium go ma.

## Statusy

- **Plan** — nagłówek `Status planu:`: `w toku` → `gotowy do review` → `w review` → `zakończony`. Po review z poprawkami wraca do `w toku`.
- **Krok** — wpis w „Kolejność prac” (jedyne źródło statusu kroku): `[ ]` zaplanowany · `[~]` w toku · `[x]` wykonany · `[-]` anulowany (z powodem).
- **Handoff** — nagłówek `Handoff:`: `szkic` (napisany przy planowaniu, poprzedni krok jeszcze go nie uzupełnił) albo `gotowy` (można realizować).

## Stan repozytorium

Każdy handoff zapisuje stan w chwili oddania:

```
- Gałąź: `<git branch --show-current>` · HEAD: `<git rev-parse --short HEAD>` · zapisano: <date +%F>
- Niezacommitowane: <git status --short | brak>
```

Plan zapisuje `Bazowy SHA` — punkt odniesienia dla review (`git diff <Bazowy SHA>`).

## Kotwice i daty

- Odnośnik do kodu: `ścieżka` → `Symbol` (klasa, metoda, funkcja, klucz). Numer linii tylko jako podpowiedź („ok. l. 120”) — rozjeżdża się po każdym kroku.
- Twierdzenie bez kotwicy oznacz „do potwierdzenia w kroku N”.
- Datę bierz z `date +%F` — nie zgaduj.

## Stopka handoffu

Każdy `<slug>.STEP{N}.md` kończy się tym blokiem, skopiowanym 1:1 — bez parafrazy i skrótów:

```markdown
---
<!-- relay-footer v1 — kopiuj 1:1, nie edytuj -->
> **Jak realizować ten plik:** skill `relay-step`. Gdyby był niedostępny: realizuj tylko
> zakres kroku; odchylenia zapisuj w „Przebieg”; zmiana zachowania, kontraktu albo istniejących
> testów — najpierw decyzja użytkownika; weryfikuj uruchomieniem, nie deklaracją. Na koniec
> zaktualizuj plan, potem uzupełnij handoff kolejnego kroku (z tą stopką) albo ustaw
> w planie `Status planu: gotowy do review`.
```

Zmiana treści stopki = nowa wersja (`v2`) i ta sama zmiana w `references/handoff-template.md`.

## Zasady wspólne

- **Samowystarczalność.** Test: czy sesja bez tej rozmowy zacznie pracę po przeczytaniu tylko handoffu i planu? Jeśli musiałaby „odkrywać” coś, co już wiesz (komendę, obejście, pułapkę, miejsce w kodzie) — dopisz to.
- **Jedno miejsce na wiedzę.** Pułapki środowiska, decyzje i zmiany tymczasowe są w planie; handoff do nich odsyła i dodaje tylko to, co dotyczy kroku.
- **Decyzje użytkownika są nieodwracalne bez niego.** Rejestr `D1, D2…` w planie; kolejne sesje ich nie podważają.
- **Nie przewiduj wyników.** Niepewne wartości oznaczaj do weryfikacji; raportuj faktyczne wyniki, także porażki.
- **Pytania numerowane.** Gdy potrzebna jest decyzja użytkownika — ponumerowane pytanie z rekomendacją i skutkiem każdej opcji.
- **Tryb subagenta** (krok uruchomiony przez `relay-run`): nie pytasz użytkownika — zapisujesz pytanie w „Przebieg” i zwracasz „Wynik kroku” ze statusem `PYTANIE` (sekcja niżej).
- **Commit tylko na prośbę użytkownika**, w formacie wymaganym przez repozytorium. Ręcznie: na koniec kroku zaproponuj komunikat i zapytaj. W `relay-run` politykę commitów ustala użytkownik na starcie, a commituje orkiestrator.
- **Konwencje repozytorium** (`CLAUDE.md`, `AGENTS.md`, `docs/conventions/` itp.) mają pierwszeństwo przed szablonami.
- **Język** jak w istniejących dokumentach `docs/plans/` (domyślnie polski); identyfikatory kodu w backtickach.

## Kontrola spójności

```bash
s=<slug>; d=docs/plans/$s
# każdy handoff ma stopkę, a jej treść jest wszędzie identyczna (jedna suma)
grep -L 'relay-footer v1' $d/$s.STEP*.md
for f in $d/$s.STEP*.md; do sed -n '/relay-footer v1/,$p' "$f" | cksum; done | sort -u
# status planu i kroki w toku
grep -n 'Status planu:' $d/$s.md
grep -nE '^[0-9]+[a-z]?\. \[~\]' $d/$s.md
```

## Wynik kroku (tryb subagenta)

Subagent kroku kończy pracę wyłącznie tym blokiem — najwyżej 40 linii; szczegóły są w „Przebieg”:

```markdown
## Wynik kroku
Status: WYKONANY | CZĘŚCIOWY | PYTANIE | BLOKADA | REVIEW
Krok: <N> — <tytuł> (`<slug>.STEP<N>.md`)
Zrobione: <1–3 zdania; przy PYTANIE i BLOKADA — do którego miejsca>
Weryfikacja: <komenda → wynik; niezweryfikowane — dlaczego | brak>
Odchylenia: <lista z odsyłaczem do „Przebieg” | brak>
Zmiana założeń kolejnych kroków: <co poprawiono w planie i szkicach | brak>
Pytania:
- Q1: <pytanie> — <kontekst w jednym zdaniu>
  - A) <opcja> — <skutek> (rekomendowana)
  - B) <opcja> — <skutek>
Następny: <`<slug>.STEP<M>.md` | review | brak>
Commit: <proponowany komunikat w formacie repozytorium | brak zmian>
```

- `WYKONANY` — krok `[x]`, handoff następnego kroku gotowy albo `Status planu: gotowy do review`.
- `CZĘŚCIOWY` — krok zawężony do zrobionej części, reszta jako krok `{N}b` z gotowym handoffem.
- `PYTANIE` — potrzebna decyzja użytkownika; krok zostaje `[~]`, pytania i stan pracy są w „Przebieg”.
- `BLOKADA` — bez działania użytkownika nie da się iść dalej (rozjazd stanu repozytorium, weryfikacja ręczna, brak dostępu, czerwony build bez rozwiązania w zakresie kroku); w „Pytania” — co ma zrobić użytkownik i jaki wynik podać.
- `REVIEW` — wskazany krok to „Review i podsumowanie”; nic nie zrobiono.

## Kto czego używa

- `relay-plan` — tworzy katalog planu, plan i handoffy z szablonów w `references/`.
- `relay-step` — realizuje krok, aktualizuje plan, uzupełnia handoff następnego kroku; w trybie subagenta zwraca „Wynik kroku”.
- `relay-review` — zleca review, zapisuje raport w `review/`, pisze „Podsumowanie”.
- `relay-run` — orkiestrator: prowadzi kroki i review z jednej sesji, zadaje pytania użytkownikowi, prowadzi `artifacts/run.md`.
- Agent `relay-runner` — realizuje jeden krok wg `relay-step` w trybie subagenta.
- Agent `relay-reviewer` — czyta plan po nazwach sekcji: Cele, Co musi zostać zachowane, Poza zakresem, Decyzje, Weryfikacja, Środowisko i pułapki, Zmiany tymczasowe, Kolejność prac.

## Pliki referencyjne

- `references/plan-template.md` — szkielet planu.
- `references/handoff-template.md` — szkielet handoffu ze stopką.
