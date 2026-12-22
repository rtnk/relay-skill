# Handoff: krok 2 — funkcje kwot i nowe zaokrąglanie

Handoff: szkic
Plan: [`money-minor-units.md`](money-minor-units.md) — przeczytaj: Cele, Decyzje, Kolejność prac, Poza zakresem, Środowisko i pułapki, oraz: Otwarte pytania (Q2, Q4), Proponowane zmiany.
Poprzednie kroki (tylko w razie potrzeby): [`STEP1`](money-minor-units.STEP1.md)
Artefakty: [`artifacts/`](artifacts/) — wyjściowe bez sufiksu, po kroku K `*_stepK.*`
Skille do załadowania: brak

## Stan repozytorium

(uzupełnia krok 1)

## Cel

Nowe faktury mają zaokrąglanie na pozycji z połówkami w górę (1 × 2.675 → 2.68), a `ledger/pricing.py` nie liczy na float. Baza i pola modelu są jeszcze typu float — `price` na końcu zapisuje do nich wartości przez `to_major`.

## Poza zakresem tego kroku

- Zmiana nazw pól, kolumn, `fmt` i `store` — krok 3.
- `service.py`: porównanie z limitem i tolerancja 0.005 — krok 3.

## Stan po kroku 1

(uzupełnia krok 1)

## Pliki i symbole

- `ledger/currency.py`: dodaj `dec`, `to_minor`, `to_major` (definicje w planie, „Proponowane zmiany”). `fmt` bez zmian.
- `ledger/pricing.py` → `price`: na pozycji netto = `to_minor(dec(qty) * dec(unit_price), waluta)`; VAT pozycji liczony od **zaokrąglonego** netto: `to_minor(<netto główne jako Decimal> * dec(vat_rate), waluta)`; sumy to sumy intów.
- `ledger/pricing.py` → `price`: `line.net` ma być intem, gdy `qty` i `unit_price` są intami (dziś `round(2 * 10, 2)` = `20` i tak wychodzi w odpowiedzi POST); w pozostałych przypadkach float.
- `ledger/pricing.py` → `late_fee`: `max(dec(saldo) * dec(late_fee_percent) / 100, dec(late_fee_min))` na wartościach **przed** zaokrągleniem, potem jedno zaokrąglenie. Zwraca wartość w jednostkach głównych do wypisania w JSON: float, ale int, gdy `late_fee_min` jest intem i jest ostro większe od procentu (dziś `max` zwraca wtedy int). `late_fee_min` 2.5 nie jest całkowite w JPY — nie zamieniaj go na jednostki mniejsze przed `max`.
- `tests/test_ledger.py` → `test_rounding`: `2.67` → `2.68` i komentarz „tak liczyliśmy zawsze” (zgoda: D1). Inne istniejące testy bez zmian.
- `CHANGELOG.md`: nowa sekcja `1.5.0` — zaokrąglanie połówek w górę na nowych fakturach i w odsetkach.

## Warunki konieczne

- Testy kontraktowe z kroku 1 zielone bez zmiany oczekiwań, w tym faktura P2 ze zrzutu nadal 2.67.
- Faktury zapisane wcześniej nie są przeliczane: `price` woła tylko `service.create_invoice`.
- Sprawdź w planie, czy na Q2 i Q4 jest odpowiedź; jeśli nie, obowiązuje założenie.

## Kroki

1. Testy nowych funkcji i zaokrąglania.
2. Zmiany w `currency.py` i `pricing.py`, `test_rounding`, `CHANGELOG.md`.
3. `make test`, potem Weryfikacja.

## Weryfikacja

- [ ] 1 × 2.675 → 2.68 PLN; 1 × 1.005 → 1.01 PLN; 1 × 0.5 → 1 JPY; 1 × 1.0005 → 1.001 KWD; −1 × 2.675 → −2.68 (Q4).
- [ ] 1000 × 0.0375 PLN, VAT 0.23 → netto 37.50, VAT 8.625 → 8.63, total 46.13 (dziś 8.62 i 46.12).
- [ ] VAT na pozycji: 1 × 0.5 PLN × 0.23 = 0.115 → 0.12; dwie takie pozycje → VAT 0.24, nie 0.23.
- [ ] `late-fee`: JPY saldo 110 → `3.0` (dziś `2.0`; Q2), JPY 1100 → 16.5 → `17.0` (dziś `16.0`), PLN 169 → `2.54`.
- [ ] `to_major(to_minor(x)) == x` dla wartości wprost z zapisu dziesiętnego przy wykładnikach 0, 2, 3; `to_minor(4.6, "PLN") == 460`.
- [ ] W `ledger/pricing.py` nie ma `round(` ani stałych float.
- [ ] `make test` zielone.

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
