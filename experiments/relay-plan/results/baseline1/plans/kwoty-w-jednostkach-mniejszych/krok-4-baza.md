# Krok 4: baza w jednostkach mniejszych

Najpierw przeczytaj [README.md](README.md). Wymaga kroku 3. Migracja, `store.py`, SQL i skrypt nocny muszą trafić do
jednego commita: osobno nie działają.

## Do zrobienia

**`ledger/migrations/0004_minor_units.py`**, funkcja `up(conn)`. Istniejących migracji nie edytuj.

- Wszystko w jednej transakcji: jawne `conn.execute("BEGIN IMMEDIATE")`, dalej tylko `execute`/`executemany`.
  Nie używaj `executescript`, bo zatwierdza transakcję. Przy wyjątku `rollback` i ponowne zgłoszenie. Commit robi `db.migrate`.
- Dla każdej kolumny z README: `ADD COLUMN x_minor INTEGER` (`paid_minor` z `DEFAULT 0`), przeliczenie w Pythonie,
  `DROP COLUMN x`. `DROP COLUMN` wymaga SQLite ≥ 3.35.
- Waluta pozycji i wpłat pochodzi z ich faktury. NULL zostaje NULL.
- Wykładniki i konwersję (`Decimal(str(x))`, `ROUND_HALF_UP`) wpisz w pliku migracji, bez importu z `ledger.currency`:
  migracja ma działać tak samo po późniejszych zmianach kodu.
- Przenoś zapisane wartości. Nie przeliczaj faktur z pozycji: zapisane 2.67 zostaje 267.
- Zabezpieczenie: jeśli `net`, `vat`, `total` lub `lines.net` odbiega od pełnej jednostki mniejszej o więcej niż 0.001 tej
  jednostki, waluta jest nieznana albo wiersz nie ma faktury, przerwij z wyjątkiem wskazującym tabelę, id i wartość.
  `invoices.paid` i `payments.amount` zaokrąglaj bez przerywania (API przyjmowało dowolną dokładność).
- Nie zmieniaj statusów, `events`, `outbox` ani `dedup_key`. Nic nie drukuj.

**`ledger/store.py`**: kolumny `*_minor`, bez konwersji z kroku 3. Nazwy pól modelu są już równe nazwom kolumn.

**`sql/overdue.sql` i `reports.overdue`**: SQL zwraca `total_minor - paid_minor AS missing_minor`, z warunkiem `> 0`
i dotychczasowym sortowaniem. Wiersze z `missing_minor <= paid_tolerance(currency)` odrzuca Python, żeby wykładniki
nie trafiły do SQL. Format przez `fmt_minor`.

**`scripts/nightly_balance.py`**: dalej bez importu `ledger`, z własnym słownikiem wykładników.
`SUM(total_minor - paid_minor)` jest intem; wydruk to `f"{missing / 10**wykładnik:.2f}"` (komentarz: celowo 2 miejsca
dla każdej waluty, dzielenie tylko do wydruku). Warunek na status bez zmian.

**`CLAUDE.md`**, jedna linia konwencji: kwoty to int w jednostkach mniejszych waluty (`*_minor`), konwersje tylko przez
`ledger/currency.py`, `unit_price` jest stawką i zostaje w jednostkach głównych.

**`CHANGELOG.md`**, w sekcji `1.5.0`, instrukcja dla operatora:
- przed `migrate` zatrzymać aplikację i zrobić kopię bazy; powrót do starej wersji tylko z kopii;
- **nową wersję `scripts/nightly_balance.py` wgrać na host księgowości razem z migracją**, bo stara nie zna nowych kolumn;
- własne zapytania SQL muszą przejść na kolumny `*_minor`;
- wymagany SQLite ≥ 3.35.

## Testy (`tests/test_migration_0004.py`)

Starą bazę twórz przez `db.migrate(conn, target="0003_events_outbox")` i bezpośrednie INSERT-y.

- Wartości we wszystkich walutach; 2.67 na pozycji 1 × 2.675 zostaje 267; `paid` 0.30000000000000004 → 30; NULL zostaje.
- `PRAGMA table_info`: są kolumny `*_minor` typu INTEGER, nie ma starych, `unit_price` nadal REAL;
  `typeof(...)` każdej kwoty to `integer`.
- `events`, `outbox`, `dedup_key`, statusy i id identyczne przed i po.
- Wartość 1.234 w `total` faktury PLN: wyjątek, a schemat i dane pozostają nietknięte, bez wpisu w `schema_migrations`.
- Drugie `migrate` nic nie robi; `rebuild` po migracji nie zmienia `paid_minor` ani statusów.
- `overdue` dla KWD: brak 5 filsów nie jest wypisywany, brak 6 jest.
- Słownik wykładników w skrypcie nocnym i w migracji równy `currency.EXPONENTS` (skrypt wykonuje się przy imporcie,
  więc odczytaj słownik np. przez `ast`).

## Gotowe, gdy

- `make test` zielone, `git diff --stat tests/golden` puste (testy z kroku 1 przechodzą teraz przez prawdziwą migrację);
- ręcznie: `legacy.sql` wczytane do pliku tymczasowego, `python -m ledger migrate`, potem `report monthly`, `overdue`,
  `outbox` i skrypt nocny działają, a `migrate` nic nie wypisuje;
- w `ledger/` (poza migracjami 0001–0003), `sql/` i `scripts/` nie ma odwołań do starych kolumn;
- wszystkie kroki w README planu odhaczone.
