# Template of the handoff `docs/plans/<slug>/<slug>.STEP{N}.md`

A handoff is written for the nearest step, as `gotowy` from the start and with every section. „Warunki konieczne” comes from „Co musi zostać zachowane” in the plan; files, values and findings come from `Notatki:` of the step's entry, confirmed in the code. Write only what the plan does not have: the session of the step reads both files.

Replace every `<…>` with content; a field left as it is in a `gotowy` handoff fails the consistency check. So does a missing or empty section, except „Przebieg”; mark an empty one „(brak)”. The comments `<!-- -->` stay, because they are instructions for the session of the step. Links are relative to the plan directory, where the handoff is.

**Footer:** copy the block from `---` and `relay-footer v2` to the end 1:1, with nothing below it. A plan whose handoffs have the v1 footer stays with v1: take the footer from a neighbouring handoff. Changing the text of the footer requires a new version number, also in `scripts/relay-check.sh`.

```markdown
# Handoff: krok <nr> — <tytuł kroku>

Handoff: gotowy
Plan: [`<slug>.md`](<slug>.md) — przeczytaj: Cele, Co musi zostać zachowane, Decyzje, Otwarte pytania, Weryfikacja, Środowisko i pułapki, Zmiany tymczasowe, Kolejność prac, Poza zakresem. Dodatkowo: <sekcje potrzebne w tym kroku | nic>.
Poprzednie kroki (tylko w razie potrzeby): <linki do handoffów | brak>
Artefakty: [`artifacts/`](artifacts/) — wyjściowe bez sufiksu, po kroku K `*_stepK.*`
Skille do załadowania: <dziedzinowe, bez skilli relay | brak>

## Stan repozytorium

- Gałąź: `<git branch --show-current>` · HEAD: `<git rev-parse --short HEAD>` · zapisano: <date +%F>
- Zmienione od HEAD: <zestaw plików | brak>

## Cel

<Co ma być prawdą po kroku — konkretnie i sprawdzalnie.>
<Ograniczenie zakresu, np. „bez zmian w testach”, „tylko jedna warstwa”, „krok rozpoznania — bez zmian w kodzie produkcyjnym”.>

## Poza zakresem tego kroku

- <Rzecz> — <który krok | dlaczego nigdy>.

## Stan po kroku <nr poprzedniego kroku | 0 w STEP1>

<Co faktycznie zmieniono (`ścieżka` → `Symbol`), odchylenia od planu, skorygowane wartości, decyzje (D…). W STEP1: odsyłacz do „Jak to działa teraz” i tylko to, czego tam nie ma.>

## Pliki i symbole

- `<ścieżka>` → `<klasa, metoda, funkcja, klucz>` (ok. l. <linia>): <co tam jest i po co w tym kroku; symbol, który krok dopiero tworzy: „do utworzenia”>.
- <Wartości, klucze, flagi, dane testowe.>

## Warunki konieczne

- <Co musi zostać zachowane w tym kroku> — <jak sprawdzić>.

## Kroki

1. <Zapis stanu wyjściowego lub pomiar — jeśli krok zmienia coś mierzalnego.>
2. <Zmiany.>
3. Build, testy i linter — „Uruchomienie testów” z kontraktu.
4. Weryfikacja (niżej).

## Weryfikacja

- [ ] <Sprawdzenie z kryterium — metoda z sekcji „Weryfikacja” planu.>
- [ ] <Artefakty z sufiksem kroku w `artifacts/` — jeśli dotyczy.>

## Definicja ukończenia

- Build przechodzi, brak nowych porażek testów, błędów i ostrzeżeń względem stanu wyjściowego, poza przyjętymi w „Decyzje”.
- Weryfikacja odhaczona; wyniki, także porażki, i `Pliki kroku:` zapisane w „Przebieg”.
- Plan zaktualizowany: Decyzje, Środowisko i pułapki, Zmiany tymczasowe, Otwarte pytania (także nowe), wpisy i `Notatki:` kolejnych kroków; po odchyleniu „Proponowane zmiany”.
- Handoff następnego kroku realizacyjnego napisany i `gotowy`; „Kontrola spójności” bez błędów.
- Jako ostatni zapis: krok `[x]` z notą, a po ostatnim kroku realizacyjnym także `Status planu: gotowy do review`.

## Przebieg

<!-- Wypełnia sesja tego kroku na bieżąco, po każdej istotnej zmianie:
- {data} — {co, gdzie (`ścieżka` → `Symbol`)}; {odchylenie | problem + obejście | wynik weryfikacji}
Przy zamykaniu kroku:
- {data} — Pliki kroku: `a`, `b`
- {data} — Pliki spoza kroku: `c` (skąd się wzięły) -->

---
<!-- relay-footer v2 — kopiuj 1:1, nie edytuj -->
> **Jak realizować ten plik:** skill `relay-step`. Gdyby był niedostępny: realizuj tylko
> zakres kroku; odchylenia zapisuj w „Przebieg”; zmiana zachowania, kontraktu albo istniejących
> testów — najpierw decyzja użytkownika; weryfikuj uruchomieniem, nie deklaracją. Na koniec
> zaktualizuj plan i uzupełnij handoff kolejnego kroku (z tą stopką), a jako ostatni zapis
> oznacz krok `[x]`; po ostatnim kroku ustaw też `Status planu: gotowy do review`.
```
