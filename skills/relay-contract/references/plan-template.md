# Szablon planu `docs/plans/<slug>/<slug>.md`

Zastąp `<…>` treścią. Sekcji nie usuwaj — pustą oznacz „(brak)”; kolejne sesje i recenzent szukają ich po nazwach. Komentarze `<!-- -->` zostają w pliku — to instrukcje dla kolejnych sesji.

```markdown
# Plan: <cel w kilku słowach>

Status planu: w toku
Bazowy SHA: `<sha>` (gałąź `<branch>`, <RRRR-MM-DD>)
Dotyczy: <obszary, moduły, kluczowe pliki>
Katalog: artefakty w [`artifacts/`](artifacts/), raporty review w [`review/`](review/)
Poprzedni plan: <[`<inny-slug>.md`](../<inny-slug>/<inny-slug>.md) | brak>

## Cele

1. <Co ma być prawdą po zakończeniu — sprawdzalnie.>

## Co musi zostać zachowane

| Element | Jak sprawdzić |
|---|---|
| <zachowanie, kontrakt publiczny, format danych, kompatybilność, konfiguracja…> | <test, komenda, scenariusz> |

## Jak to działa teraz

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

- **D1** (<agent | użytkownik>, <RRRR-MM-DD>): <wybrana opcja> — <uzasadnienie>. Odrzucone: <alternatywa>.

## Otwarte pytania

- **Q1:** <pytanie> — założenie do czasu odpowiedzi: <…>; wpływa na kroki: <…>.

## Weryfikacja

<Jak sprawdzamy cele — tej samej metody używają kroki i review.>

| Cel | Metoda (komenda, scenariusz, dane, warunki) | Wartość wyjściowa | Oczekiwana |
|---|---|---|---|
| 1 | <…> | <wartość | do ustalenia w kroku N> | <…> |

## Środowisko i pułapki

- Build: `<komenda>` · testy: `<komenda>`
- <Pułapka> — <obejście z gotową komendą>.

## Zmiany tymczasowe

<!-- Kod dodany tylko na czas prac (diagnostyka, flagi, stuby): `ścieżka` → `Symbol`, krok, kiedy usunąć. Przed review lista pusta albo z uzasadnieniem. -->
(brak)

## Kolejność prac

Każdy krok to jedna świeża sesja z handoffem `<slug>.STEP{N}.md` w tym katalogu. Statusy: `[ ]` zaplanowany · `[~]` w toku · `[x]` wykonany · `[-]` anulowany.

1. [ ] **<Krok 1>.** <Zakres w 1–3 zdaniach.> Handoff: [`STEP1`](<slug>.STEP1.md)
2. [ ] **<Krok 2>.** <…> Handoff: [`STEP2`](<slug>.STEP2.md)

R. [ ] **Review i podsumowanie.** Skill `relay-review`, agent `relay-reviewer`, raporty w `review/`. Bez handoffu.

<!-- Wpis po wykonaniu kroku:
1. [x] **<Krok 1>.** Wykonany <RRRR-MM-DD>, handoff: [`STEP1`](<slug>.STEP1.md).
   Zmiany: … Odchylenia: … Decyzje: D… Artefakty: `artifacts/*_step1.*` -->

## Poza zakresem

- <Co świadomie nie jest robione> — <powód | odsyłacz do sekcji>.

<!-- Sekcję „## Podsumowanie” dopisuje skill relay-review po zakończonym review. -->
```
