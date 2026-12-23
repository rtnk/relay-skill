# Template of the plan `docs/plans/<slug>/<slug>.md`

Replace every `<…>` with content; a field left as it is fails the consistency check. Do not remove sections, mark an empty one „(brak)”: later sessions and the reviewer look them up by name. „Kolejność prac” stays the last section. The comments `<!-- -->` stay in the file, because they are instructions for later sessions.

```markdown
# Plan: <cel w kilku słowach>

Status planu: szkic
Tryb: <pełny | lekki>
Gałąź robocza: `<git branch --show-current>` · docelowa: `<origin/main | main | inna>`
Bazowy SHA: `<git rev-parse --short HEAD>` (<date +%F>)
Dotyczy: <obszary, moduły, kluczowe pliki>
Katalog: artefakty w [`artifacts/`](artifacts/), raporty review w [`review/`](review/)
Poprzedni plan: <link względny do planu | brak>

## Cele

1. <Co ma być prawdą po zakończeniu — sprawdzalnie.>

## Co musi zostać zachowane

| Element | Jak sprawdzić |
|---|---|
| <zachowanie, kontrakt publiczny, format danych, kompatybilność, konfiguracja…> | <test, komenda, scenariusz S…> |

## Jak to działa teraz

<!-- Stan z chwili planowania; kroki tej sekcji nie aktualizują. -->
<Mechanizm z kotwicami `ścieżka` → `Symbol`: ścieżki wywołań, zależności, kto czego używa i kiedy.>

## Problemy

| # | Element | Teraz | Oczekiwane | Krok |
|---|---|---|---|---|
| 1 | <…> | <…> | <…> | <…> |

<Wartości: z pomiaru (podaj warunki) albo z wyliczenia (pokaż je). Niepewne: „do potwierdzenia w kroku N”.>

## Proponowane zmiany

### <Obszar>

<Co, dlaczego, ograniczenia. Odwołanie do decyzji: D1.>

## Decyzje

- **D1** (<agent | użytkownik>, <date +%F>): <wybrana opcja> — <uzasadnienie>. Odrzucone: <alternatywa>.

## Otwarte pytania

<!-- Po odpowiedzi: wpis w „Decyzje”, a na końcu pytania dopisek „→ D{n}”. Pytania nie usuwaj. -->
- **Q1:** <pytanie> — opcje ze skutkami: <A (rekomendowana), B>; założenie do czasu odpowiedzi: <…>; wpływa na kroki: <…>.

## Weryfikacja

<Jak sprawdzamy cele — tej samej metody używają kroki i review. Pomiar albo komendę, która nie mieści się w komórce, opisz pod tabelą jako blok M1, M2… i odwołaj się do niej.>

| Cel | Metoda (komenda, scenariusz S…, dane, warunki) | Wartość wyjściowa | Oczekiwana |
|---|---|---|---|
| 1 | <…> | <wartość | do ustalenia w kroku N> | <…> |

### Scenariusze

<!-- Zasady: kontrakt, „Scenariusze”. Wyniki są w review/scenarios_r{K}.md, nie tutaj. Nie ma czego uruchomić → zamiast bloków „(brak) — {powód}”.
Scenariusz użytkownika ma nagłówek: **S{n} · użytkownik (powód: {czego agent nie ma albo nie może})** — {zachowanie} -->
**S1 · agent** — <zachowanie widoczne z zewnątrz>
- Warunki: <stan, konto i dane przed startem>
- Działania: 1. <…> 2. <…>
- Oczekiwane: <co dokładnie widać, także po odświeżeniu albo ponownym uruchomieniu>

## Środowisko i pułapki

- Build: `<komenda>` · testy: `<komenda>` · linter: `<komenda | brak>`
- Aplikacja: <start: komenda z wolnym portem i tymczasowymi danymi · gotowa, gdy … · sterowanie: przeglądarka, API, CLI… · dane i konta: … · sprzątanie: … · sprawdzone: data | brak — powód | ustala krok N>
- Stan wyjściowy: <podsumowanie buildu i testów na bazowym SHA, szczegóły: [`artifacts/baseline.md`](artifacts/baseline.md) | nieustalony — powód, ustala krok 1>
- <Pułapka> — <obejście z gotową komendą>.

## Zmiany tymczasowe

<!-- Kod dodany tylko na czas prac (diagnostyka, flagi, stuby): `ścieżka` → `Symbol`, krok, kiedy usunąć. Przed review końcowym lista pusta albo z uzasadnieniem. -->
(brak)

## Poza zakresem

- <Co świadomie nie jest robione> — <powód | odsyłacz do sekcji>.

## Kolejność prac

Handoff `STEP{N}` pisze krok poprzedni przy zamykaniu, więc dalsze kroki mają tu tylko `Notatki:`. Wpisy `P{n}` i `R` to review, bez handoffu. Statusy: `[ ]` zaplanowany · `[~]` w toku · `[x]` wykonany · `[-]` anulowany.

1. [ ] **<Krok 1>.** <Zakres w 1–3 zdaniach.> Handoff: [`STEP1`](<slug>.STEP1.md)
2. [ ] **<Krok 2>.** <Zakres w 1–3 zdaniach.>
   Notatki: <kotwice, wartości i ustalenia z analizy, których nie ma w innych sekcjach planu | brak>

R. [ ] **Review i podsumowanie.**

<!-- Wpis review pośredniego, w osobnym akapicie po kroku:

P{n}. [ ] **Review pośredni po kroku {N}.** Zakres: kroki {M}–{N}; cele: {numery}; scenariusze: {numery, tylko gdy opierają się na nich dalsze kroki}.

Kto pisze handoff kroku, przenosi do niego `Notatki:`, a w ich miejsce wstawia: Handoff: [`STEP{N}`]({slug}.STEP{N}.md)
Wpis w trakcie kroku: `[~]`, a po tytule „W toku {data}.”
Wpis po wykonaniu kroku:

{N}. [x] **{tytuł}.** Wykonany {data}, handoff: [`STEP{N}`]({slug}.STEP{N}.md).
   Zmiany: … Odchylenia: … Skorygowane wartości: … Decyzje: D… Artefakty: `artifacts/*_step{N}.*` -->

<!-- Sekcję „## Podsumowanie” dopisuje skill relay-review po zakończonym review. -->
```
