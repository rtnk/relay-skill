# Szablon handoffu `docs/plans/<slug>/<slug>.STEP{N}.md`

Zastąp `<…>` treścią. Sekcji nie usuwaj — pustą oznacz „(brak)”. Komentarze `<!-- -->` zostają (to instrukcje dla sesji kroku). Stopkę kopiuj 1:1 z `relay-contract`. Linki są względne — handoff leży w katalogu planu.

**Szkic** (pisany przy planowaniu): wypełnij co najmniej Cel, Poza zakresem tego kroku, Pliki i symbole, Weryfikacja. Resztę uzupełnia sesja poprzedniego kroku i zmienia `Handoff: szkic` na `Handoff: gotowy`.

```markdown
# Handoff: krok <N> — <tytuł>

Handoff: <szkic | gotowy>
Plan: [`<slug>.md`](<slug>.md) — przeczytaj: Cele, Decyzje, Kolejność prac, Poza zakresem, Środowisko i pułapki<, oraz: …>.
Poprzednie kroki (tylko w razie potrzeby): [`STEP<N-1>`](<slug>.STEP<N-1>.md)
Artefakty: [`artifacts/`](artifacts/) — wyjściowe bez sufiksu, po kroku K `*_stepK.*`
Skille do załadowania: <lista | brak>

## Stan repozytorium

- Gałąź: `<branch>` · HEAD: `<sha>` · zapisano: <RRRR-MM-DD>
- Niezacommitowane: <git status --short | brak>

## Cel

<Co ma być prawdą po kroku — konkretnie i sprawdzalnie.>
<Ograniczenie zakresu, np. „bez zmian w testach”, „tylko warstwa <X>”, „krok rozpoznania — bez zmian w kodzie produkcyjnym”.>

## Poza zakresem tego kroku

- <Rzecz> — <który krok | dlaczego nigdy>.

## Stan po kroku <N-1>

<Co faktycznie zmieniono (`ścieżka` → `Symbol`), odchylenia od planu, skorygowane wartości, decyzje (D…). W STEP1: stan wyjściowy kodu w obszarze zmiany.>

## Pliki i symbole

- `<ścieżka>` → `<Symbol>` (ok. l. <nr>): <co tam jest i po co w tym kroku>.
- <Wartości, klucze, flagi, dane testowe.>

## Warunki konieczne

- <Co musi zostać zachowane w tym kroku> — <jak sprawdzić>.

## Kroki

1. <Zapis stanu wyjściowego lub pomiar — jeśli krok zmienia coś mierzalnego.>
2. <Zmiany.>
3. Build i testy — komendy z „Środowisko i pułapki” w planie.
4. Weryfikacja (niżej).

## Weryfikacja

- [ ] <Sprawdzenie z kryterium — metoda z sekcji „Weryfikacja” planu.>
- [ ] <Artefakty `artifacts/*_step<N>.*` — jeśli dotyczy.>

## Definicja ukończenia

- Build i testy zielone, brak nowych błędów i ostrzeżeń w zmienionych plikach.
- Weryfikacja odhaczona; wyniki, także porażki, zapisane w „Przebieg”.
- Plan zaktualizowany: Kolejność prac, Decyzje, Środowisko i pułapki, Zmiany tymczasowe.
- Handoff kolejnego kroku gotowy albo `Status planu: gotowy do review`.

## Przebieg

<!-- Wypełnia sesja tego kroku na bieżąco, po każdej istotnej zmianie:
- <RRRR-MM-DD> — <co, gdzie (`ścieżka` → `Symbol`)>; <odchylenie | problem + obejście | wynik weryfikacji> -->

---
<!-- relay-footer v1 — kopiuj 1:1, nie edytuj -->
> **Jak realizować ten plik:** skill `relay-step`. Gdyby był niedostępny: realizuj tylko
> zakres kroku; odchylenia zapisuj w „Przebieg”; zmiana zachowania, kontraktu albo istniejących
> testów — najpierw decyzja użytkownika; weryfikuj uruchomieniem, nie deklaracją. Na koniec
> zaktualizuj plan, potem uzupełnij handoff kolejnego kroku (z tą stopką) albo ustaw
> w planie `Status planu: gotowy do review`.
```
