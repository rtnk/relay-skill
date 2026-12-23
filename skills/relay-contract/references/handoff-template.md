# Szablon handoffu `docs/plans/<slug>/<slug>.STEP{N}.md`

Handoff powstaje dla najbliższego kroku, od razu jako `gotowy`, z wszystkimi sekcjami: „Warunki konieczne” z „Co musi zostać zachowane” planu, pliki, wartości i ustalenia z `Notatki:` wpisu kroku, potwierdzone w kodzie. Pisz tylko to, czego nie ma w planie: sesja kroku przeczyta oba pliki.

Zastąp każde `<…>` treścią — pole zostawione dosłownie w handoffie `gotowy` to błąd w „Kontroli spójności”. Sekcji nie usuwaj — pustą oznacz „(brak)”; brakująca albo pusta (poza „Przebieg”) to też błąd. Komentarze `<!-- -->` zostają (to instrukcje dla sesji kroku). Stopkę kopiuj 1:1; pod nią nic nie dopisuj. Linki są względne — handoff leży w katalogu planu.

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
