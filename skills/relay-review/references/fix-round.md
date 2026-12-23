# Poprawki i kolejna runda

Numery punktów bez nazwy pliku odnoszą się do `relay-review`.

## Kroki poprawek

1. Pogrupuj znaleziska w jak najmniej kroków mieszczących się w jednej sesji; zakres kroku = ID znalezisk. Numer i miejsce wg „Kolejność prac” w kontrakcie: przed `P*` pierwsza wolna litera po ostatnim kroku (`3b`), przed `R` kolejny numer.
2. Napisz handoff pierwszego z nich wg szablonu, `gotowy`; kolejnym wystarczą `Notatki:` we wpisie z tym samym zakresem wiedzy:
   - „Stan repozytorium” — bieżący; „Stan po kroku K” — ostatni zamknięty krok, z jego „Przebieg”, i link do raportu,
   - „Pliki i symbole” — kotwice z raportu; brakującą oznacz „do potwierdzenia w kroku {N}”,
   - „Weryfikacja” — dla każdego ID sprawdzenie, które pokaże, że znalezisko zniknęło, oraz metody z planu dla dotkniętych celów i warunków.
3. Potem w jednym zapisie planu: wpisy kroków bezpośrednio przed wpisem review, wpis review z powrotem `[ ]` (noty rund zostają), `Status planu: w toku`.

   ```markdown
   3b. [ ] **Poprawki po review pośrednim.** Zakres: R1-1, R1-2. Handoff: [`STEP3b`](<slug>.STEP3b.md)

   P1. [ ] **Review pośredni po kroku 3.** Zakres: kroki 1–3; cele: 1, 2.
      Runda 1: [raport](review/review_r1.md), drzewo: 3f2a9c1…, werdykt: WYMAGA POPRAWEK, decyzje: D4–D5
   ```

Handoffu następnego kroku realizacyjnego za `P*` nie zmieniaj, poza dopisaniem znalezisk odłożonych do niego — zaktualizuje go ostatni krok poprawek przy zamykaniu.

## Scenariusze w kolejnej rundzie

Podziel scenariusze agenta, które obejmuje ten wpis:

- **dotknięte** — bez wyniku `działa` w poprzedniej rundzie, powiązane z poprawionym znaleziskiem albo z celem lub warunkiem, na który mogły wpłynąć `Pliki kroku:` poprawek. Wątpliwość → dotknięty,
- **pozostałe**,
- **rozstrzygnięte** — wynik z `→ D<n>`; tych nie zlecaj.

| Sytuacja | Co zlecić `relay-verifier` |
|---|---|
| `Pliki kroku:` poprawek to wyłącznie testy i dokumentacja | nic |
| `P*` | dotknięte; nie ma takich → nic |
| `R` | `Scenariusze: <dotknięte>; potem: <pozostałe>`; nie ma dotkniętych → wszystkie pozostałe w `Scenariusze:` |

Scenariusze po `potem:` agent przejdzie tylko wtedy, gdy wszystkie dotknięte działają: po porażce i tak będzie kolejna runda. Wiersze niezlecone i pominięte przepisz z poprzedniego raportu wg `references/scenarios.md` z `relay-contract`.
