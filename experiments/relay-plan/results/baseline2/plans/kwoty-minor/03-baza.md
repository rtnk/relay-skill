# Krok 3: migracja bazy, SQL i skrypt nocny

Najpierw przeczytaj [przegląd](00-przeglad.md). Wymaga kroku 2 (kod liczy na `*_minor`, a `store.py` tymczasowo
przelicza na kolumny REAL).

**Cel:** kolumny INTEGER z sufiksem `_minor`, bez starych kolumn. Migracja, `store.py`, SQL i skrypt muszą wejść
w jednym commicie: `db.migrate` uruchamia każdy plik z `ledger/migrations/`, a stary kod nie działa na nowym schemacie.

## Do zrobienia

**`ledger/migrations/0004_minor_units.py`**

| tabela | zmiana |
|---|---|
| `invoices` | `net`, `vat`, `total`, `paid` → `net_minor`, `vat_minor`, `total_minor`, `paid_minor` (`DEFAULT 0`) |
| `lines` | `net` → `net_minor`; `qty`, `unit_price`, `vat_rate` bez zmian (REAL) |
| `payments` | `amount` → `amount_minor` |
| `events`, `outbox` | bez zmian |

- **Przebudowa tabel:** utwórz `invoices_new`, `lines_new`, `payments_new`, przepisz wiersze, usuń stare i zmień
  nazwy nowych. Nie używaj `ALTER TABLE ... DROP COLUMN` — wymaga SQLite 3.35, a Python 3.11 działa też ze
  starszym. Zachowaj `id`, `dedup_key`, `UNIQUE` na `number` i `dedup_key`, klucze główne i `REFERENCES invoices(id)`.
- **Atomowość:** zacznij `up` od `conn.execute("BEGIN IMMEDIATE")`, przy wyjątku zrób `rollback` i rzuć go dalej.
  Bez jawnego `BEGIN` moduł `sqlite3` zatwierdza DDL od razu i przerwana migracja zostawia bazę w połowie.
  Nie używaj `executescript`, bo zatwierdza otwartą transakcję. Zatwierdza `db.migrate`, razem z wpisem
  w `schema_migrations`.
- **Przeliczanie:** w Pythonie, `Decimal(str(x)).scaleb(wykładnik)`, `ROUND_HALF_UP`, w walucie faktury (dla `lines`
  i `payments` przez `invoice_id`). Nie mnóż przez 100 w SQL. Wykładniki i przeliczanie wpisz w pliku migracji, by
  późniejsze zmiany w `currency.py` jej nie zmieniły.
- **Kontrola:** `net`, `vat`, `total` faktury i `net` pozycji muszą przeliczyć się dokładnie, bez zaokrąglania.
  Jeśli nie, przerwij z numerem faktury w komunikacie. `paid` i `amount` wolno zaokrąglić (szum float, stare
  wpłaty z ułamkiem).
- `paid_minor` licz z kolumny `paid`, nie z wpłat ani zdarzeń. `status` przepisz.
- Niczego nie wypisuj — wyjście `migrate` ma zostać puste.

**`store.py`** — usuń tymczasowe przeliczanie; kolumny `*_minor` czytane i zapisywane wprost.

**`sql/overdue.sql`** — `total_minor - paid_minor AS missing`, warunek `total_minor - paid_minor > 0`, sortowanie bez
zmian. W `reports.overdue` pomiń wiersze z `missing <= paid_tolerance(currency)` (istotne dla KWD) i formatuj
`missing` przez `fmt` bez `to_minor`.

**`scripts/nightly_balance.py`**
- Działa na innym hoście, więc nadal bez importu `ledger`. Wykładniki walut wpisz w skrypcie, z komentarzem
  wskazującym na `ledger/currency.py`.
- Sumuj `total_minor - paid_minor` w SQL. Wydruk: `f"{missing / 10 ** wykładnik:.2f}"`. Dwa miejsca zostają dla
  każdej waluty, także JPY i KWD. Dzielenie do float tylko przy wydruku zachowuje dzisiejsze bajty dla KWD.

**Testy: `tests/test_migration.py`**
- Zrzut `prod_v3.sql` po `migrate`: `typeof` każdej kolumny `*_minor` to `integer`; starych kolumn nie ma; `events`,
  `outbox` i `dedup_key` są identyczne; faktura 2.67 ma `total_minor` 267; `unit_price` 0.0375 bez zmian.
- Drugie `migrate` nic nie zmienia. Pusta baza też się migruje.
- `UNIQUE` na `number` i `dedup_key` nadal działa.
- Awaria w trakcie (np. niedokładna wartość `total` w ostatniej fakturze): schemat i dane bez zmian, brak wpisu
  w `schema_migrations`, a po naprawie danych `migrate` przechodzi.
- `paid` równe 0.30000000000000004 PLN → 30; wpłata 10.5 JPY → 11, status bez zmian.
- Stary schemat daje `db.migrate(conn, "0003_events_outbox")`.

**Dokumentacja** — w `CHANGELOG.md` w `## 1.5.0` oraz krótko w `README.md`:
- przed `python -m ledger migrate` zatrzymać procesy używające bazy i zrobić jej kopię; powrót do starej wersji
  tylko przez odtworzenie kopii;
- `scripts/nightly_balance.py` na hoście księgowości podmienić razem z migracją, bo stary nie zadziała na nowej
  bazie, a nowy na starej;
- własne zapytania SQL do kolumn z kwotami trzeba poprawić; pliki w `config/` zostają bez zmian.

## Porównanie ze starą wersją

Jednorazowo, poza repozytorium. Rozpakuj `fea37ac` do katalogu tymczasowego i zbuduj nim bazę z kilkuset losowymi
fakturami i wpłatami w czterech walutach. Skopiuj ją i zmigruj kopię nowym kodem. Na obu bazach, każdą swoją wersją
kodu, wykonaj te same operacje: `GET` i `late-fee` wszystkich faktur, nowe faktury i wpłaty, ponowny import wyciągu,
oba raporty, `overdue`, `outbox`, `rebuild`, skrypt nocny. Porównaj wyjścia przez `diff`. Każdą różnicę przypisz do
punktu listy „Dopuszczalne różnice” w przeglądzie; nieprzypisana to błąd do naprawienia.

## Gotowe, gdy

- `make test` przechodzi, a pliki w `tests/fixtures/` są niezmienione względem kroku 1.
- Porównanie nie pokazuje nieprzypisanych różnic.
- `grep -rn "do usunięcia w kroku 3" ledger/` nic nie znajduje.
- `git diff fea37ac -- config ledger/migrations/0001_init.py ledger/migrations/0002_payments.py ledger/migrations/0003_events_outbox.py` jest pusty.
