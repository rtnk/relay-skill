# Krok 1: testy utrwalające obecne wyjścia

Najpierw przeczytaj [przegląd](00-przeglad.md).

**Cel:** zapisać bajt w bajt to, co system dziś zwraca, aby kroki 2 i 3 wykryły każdą niezamierzoną zmianę.
Nie zmieniaj `ledger/`, `scripts/`, `sql/` ani `config/`.

## Do zrobienia

1. `tests/fixtures/prod_v3.sql` — zrzut (`conn.iterdump()`) bazy zbudowanej **obecnym** kodem, po migracjach
   0001–0003. Zrzut tekstowy, bo `.gitignore` pomija `*.db`. Zawartość:
   - faktury w PLN, EUR, JPY i KWD, o statusach `issued`, `to_approve`, `partial` i `paid`;
   - faktura PLN z pozycją 1 × 2.675, VAT 0 (dziś total 2.67) — po migracji ma zostać 2.67;
   - pozycja 1000 × 0.0375, VAT 0.23;
   - faktura KWD z niedopłatą 0.005, czyli o statusie `paid`; dobierz kwoty tak, by `overdue` jej nie pokazywał;
   - nadpłacona faktura (ujemne saldo);
   - wpłaty przez API i przez `import-bank` (z `dedup_key`), w tym kwota ze spacją: `1 234,50`.

2. `tests/fixtures/bank.csv` — wyciąg użyty przy budowie bazy.

3. `tests/fixtures/golden/` — oczekiwane wyjścia wygenerowane obecnym kodem na kopii bazy ze zrzutu:
   - `GET /invoices/<nr>` i `GET /invoices/<nr>/late-fee` dla każdej faktury (w tym JPY z opłatą minimalną,
     dziś `{"late_fee": 2.0}`);
   - `report monthly`, `report vat`, `overdue <dzień>`, `outbox`, `scripts/nightly_balance.py`;
   - `import-bank` tego samego wyciągu ponownie (wynik `0`);
   - `rebuild`, a po nim `GET` wszystkich faktur i `report monthly`;
   - nowa faktura i wpłata przez API na tej bazie: odpowiedzi, nowe wiersze `outbox` (treść i podpis)
     oraz nowe wiersze `events` (kolumna `data`).

4. `tests/test_compat.py` — wczytuje zrzut do bazy w `tmp_path`, woła `db.migrate` i porównuje wyjścia
   z plikami. Dziś `migrate` nic tu nie robi, od kroku 3 wykona migrację. Polecenia i skrypt uruchamiaj przez
   `subprocess` i porównuj bajty stdout. Asercje nie mogą czytać kolumn z kwotami, bo zmienią nazwy.

5. Osobne testy na zachowania łatwe do zgubienia:
   - **int w JSON:** gdy `qty` i `unit_price` w żądaniu są liczbami całkowitymi (`2`, `10`), odpowiedź na
     `POST /invoices` ma w pozycji `"net": 20`, a późniejszy `GET` — `"net": 20.0`;
   - **własny config** (`LEDGER_CONFIG` w podprocesie): `"late_fee_min": 3` daje `{"late_fee": 3}` bez `.0`,
     gdy wygrywa minimum; raport z kolumnami `id`, `status`, `due`, `net`, `balance` formatuje jako kwoty tylko
     `net` i `balance`;
   - **skrypt nocny:** zawsze dwa miejsca po przecinku, także dla JPY i KWD;
   - **`dedup_key`:** dla `F-1`, `4,60`, `2026-01-05` w bazie jest `sha1("F-1|4.6|2026-01-05")`.

Dane do plików wzorcowych nie mogą trafiać w różnice wymienione w przeglądzie jako dopuszczalne: bez połówek
w nowych fakturach i opłatach, bez wpłat z ułamkiem jednostki mniejszej, bez sum wpłat z szumem float.
Zapisany w zrzucie wynik 2.67 jest w porządku, bo to istniejąca faktura.

Generatora wzorców nie dodawaj do testów ani do `make`. Wzorców nie wolno odtwarzać nowszym kodem.

## Gotowe, gdy

- `make test` przechodzi, a `git diff fea37ac -- ledger scripts sql config` jest pusty.
- Próbna zmiana (np. `.2f` → `.3f` w skrypcie nocnym, potem cofnięta) wywraca testy.
