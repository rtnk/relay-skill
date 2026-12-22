# Handoff: krok 2 — obliczenia na liczbach całkowitych

Handoff: szkic
Plan: [`amounts-minor-units.md`](amounts-minor-units.md) — przeczytaj: Cele, Decyzje, Kolejność prac, Poza zakresem, Środowisko i pułapki, oraz: Co musi zostać zachowane, Jak to działa teraz, Proponowane zmiany, Otwarte pytania.
Poprzednie kroki (tylko w razie potrzeby): [`STEP1`](amounts-minor-units.STEP1.md)
Artefakty: [`artifacts/`](artifacts/) — wyjściowe bez sufiksu, po kroku K `*_stepK.*`
Skille do załadowania: brak

## Stan repozytorium

- Gałąź: `<uzupełnia krok 1>` · HEAD: `<sha>` · zapisano: <data>
- Niezacommitowane: <uzupełnia krok 1>

## Cel

Wszystkie kwoty w pamięci są intami w jednostkach mniejszych, obliczenia idą na int/`Decimal`, a nowe faktury zaokrąglają połówki w górę na pozycji (2,675 → 2,68). Schemat bazy bez zmian: `store` tymczasowo konwertuje na granicy z kolumnami REAL. Testy złote przechodzą bez zmian wzorców.

## Poza zakresem tego kroku

- Migracja, nazwy kolumn, `sql/overdue.sql`, `scripts/nightly_balance.py`, `CHANGELOG.md` — krok 3.
- Zmiana typu lub nazwy `unit_price`, `qty`, `vat_rate` — nigdy (D1).
- Zmiana formatu `events` i konfiguracji — nigdy (D3, kontrakt).

## Stan po kroku 1

<Uzupełnia sesja kroku 1: nazwy plików testów złotych, co obejmują, odchylenia.>

## Pliki i symbole

- `ledger/currency.py`: dodaj `dec`, `to_minor`, `to_number`, `tolerance`; `fmt` przyjmuje jednostki mniejsze. Dokładne zachowanie: plan, „Proponowane zmiany”.
- `ledger/models.py`: `Line.net_minor`, `Invoice.net_minor/vat_minor/total_minor/paid_minor` (int, domyślnie 0), właściwość `balance_minor` = `total_minor - paid_minor` bez zaokrąglania.
- `ledger/pricing.py` → `price`: netto pozycji = `to_minor(dec(qty) * dec(unit_price), waluta)`; VAT pozycji = `net_minor * dec(vat_rate)` zaokrąglone `ROUND_HALF_UP` do int; faktura = sumy intów.
- `ledger/pricing.py` → `late_fee(invoice, limits)`: opłata = `balance_minor * dec(procent) / 100` (Decimal, jeszcze niezaokrąglona), minimum = `dec(late_fee_min) * 10**wykładnik`; `max` przed zaokrągleniem, potem połówki w górę (Q2). Na wyjściu API liczba przez `to_number`, **ale int, gdy minimum jest ściśle większe od opłaty i `late_fee_min` jest intem** (dziś `round(3, 2)` → `3`).
- `ledger/service.py` → `create_invoice`: limit porównuj jako `total_minor <= dec(limit) * 10**wykładnik`, bez zaokrąglania limitu. `events` i webhook dostają `to_number(...)`.
- `ledger/service.py` → `register_payment`: przyjmuje kwotę w jednostkach mniejszych; `paid` gdy `balance_minor <= tolerance(waluta)`. `amount` w `events` i webhooku przez `to_number` — zawsze float (`10.0` dla wejścia `10`).
- `ledger/api.py` → `_view`: `to_number` dla `net, vat, total, paid, balance` i `lines[].net`. **Wyjątek: `lines[].net` jest intem, gdy `qty` i `unit_price` są oba typu int** (tylko odpowiedź POST; z bazy REAL wracają floaty). `qty`, `unit_price`, `vat_rate` oddawaj bez zmian — dlatego `json.loads` żądania zostaje bez `parse_float`.
- `ledger/api.py` → `handle`, wpłata: dziś `float(data["amount"])` przyjmuje int, float i tekst (także ze spacjami wokół). Zachowaj to: tekst → `Decimal(tekst)`, liczba → `dec`; potem `to_minor`. Błędny tekst nadal ma dawać `ValueError` (`decimal.InvalidOperation` nim nie jest).
- `ledger/bank_import.py` → `parse_amount`: zwraca `Decimal` w jednostkach głównych (ta sama obsługa NBSP, spacji, przecinka, `ValueError` dla śmieci). `dedup_key` liczony **przed** zaokrągleniem, z tekstu równego dawnemu `str(float)`: `format(d.normalize(), "f")` + `.0`, gdy brak kropki (`4,60` → `4.6`, `30,00` → `30.0`). Zgodność z `str(float(t))` sprawdzona na 300 tys. losowych kwot do 10^10. Na jednostki mniejsze przelicz dopiero po `get_invoice`, bo potrzebna jest waluta (JPY `30,00` → 30, nie 3000); `has_payment` nadal sprawdzaj wcześniej.
- `ledger/events.py` → `rebuild`: kwoty z JSON przez `parse_float=Decimal`; sumuj **dokładnie w jednostkach głównych, a zaokrąglaj sumę na końcu** dla każdej faktury (stare wpisy mogą mieć ułamki grosza: 10.005 + 10.005 = 20.01, nie 20.02). Faktury z `paid_minor == 0` zachowują status jak dziś.
- `ledger/reports.py` → `render`: zamiast `isinstance(value, float)` jawna mapa `net, vat, total, paid, balance` → pola `*_minor`, formatowane `fmt`; pozostałe kolumny (`id`, `due`, `status`…) bez zmian. Nazwy kolumn w konfiguracji są kontraktem.
- `ledger/reports.py` → `overdue`: SQL jeszcze na REAL; `to_minor(missing)`, a wiersze z `missing_minor <= tolerance(waluta)` pomiń w Pythonie. Warunek w Pythonie zostaje po kroku 3, konwersja jest tymczasowa.
- `ledger/store.py`: przy odczycie `to_minor`, przy zapisie `to_number`; `_load` nie może już robić `Invoice(**wiersz)` wprost. Wpis w „Zmiany tymczasowe” planu.
- `tests/test_ledger.py` → `test_rounding`: `2.67` → `2.68` i komentarz; zgoda użytkownika w D5.

## Warunki konieczne

- Pliki wzorcowe i pozostałe asercje bez zmian — `git diff` na `tests/`.
- Baza po tym kroku ma ten sam schemat i te same wartości REAL — test złoty na starej bazie.

## Kroki

1. Sprawdź w planie, czy Q1–Q3 mają odpowiedzi; bez nich obowiązują założenia.
2. `currency` z testami jednostkowymi, potem reszta warstw (pliki wyżej), `test_rounding`.
3. Nowe testy: 1.005 → 1.01, −2.675 (Q1), VAT 10.5 × 0.23 = 2.415 → 2.42, KWD i JPY, limit dokładnie na granicy, `late_fee` na połówce (2.51), wpłata 10.005, wpłaty 0.1 + 0.2 → `paid` `0.3`, `balance` `0.0`; `dedup_key` równy dawnemu dla listy kwot z `artifacts/baseline_probe.txt`; `qty` jako tekst nadal błąd.
4. Testy i weryfikacja.

## Weryfikacja

- [ ] `make test` zielone; wzorce z kroku 1 nietknięte.
- [ ] `grep -nE 'float|round\(' -r ledger` — tylko `to_number`, `dec`, adnotacje `qty`/`unit_price`/`vat_rate`.
- [ ] Import wyciągu do bazy, w której wpłaty dodał stary kod → `0`.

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
