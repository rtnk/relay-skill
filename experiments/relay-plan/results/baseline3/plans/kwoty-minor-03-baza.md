# Krok 3: migracja bazy

Najpierw przeczytaj `kwoty-minor-00-przeglad.md`. Wymaga gotowych kroków 1 i 2.

**Cel:** kolumny INTEGER `_minor` zamiast REAL, a wszystko, co czyta bazę, przechodzi na nie jednocześnie.

## `ledger/migrations/0004_minor_units.py`

Istniejących migracji nie edytuj. Kod sprawdzony na prototypie:

```python
"""Kwoty REAL w jednostkach głównych -> INTEGER w jednostkach mniejszych waluty faktury."""
from decimal import ROUND_HALF_UP, Decimal

EXPONENTS = {"PLN": 2, "EUR": 2, "JPY": 0, "KWD": 3}  # zamrożona kopia: migracja nie zależy od kodu


def _minor(value, currency):
    if value is None:
        return None
    exact = Decimal(repr(value)).quantize(Decimal("0.000001"))  # usuwa szum sum float (0.30000000000000004)
    return int(exact.scaleb(EXPONENTS[currency]).quantize(Decimal(1), ROUND_HALF_UP))


def _exact(value, currency, what):
    minor = _minor(value, currency)
    if minor is not None and minor / 10 ** EXPONENTS[currency] != value:
        raise ValueError(f"{what}: {value!r} {currency} nie jest wielokrotnością jednostki mniejszej")
    return minor


def up(conn):
    conn.execute("BEGIN IMMEDIATE")
    try:
        _up(conn)
    except BaseException:
        conn.rollback()
        raise


def _up(conn):
    for table, column in (("invoices", "net_minor INTEGER"), ("invoices", "vat_minor INTEGER"),
                          ("invoices", "total_minor INTEGER"), ("invoices", "paid_minor INTEGER DEFAULT 0"),
                          ("lines", "net_minor INTEGER"), ("payments", "amount_minor INTEGER")):
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column}")
    for r in conn.execute("SELECT id, number, currency, net, vat, total, paid FROM invoices").fetchall():
        cur, what = r["currency"], f"faktura {r['number']}"
        conn.execute("UPDATE invoices SET net_minor=?, vat_minor=?, total_minor=?, paid_minor=? WHERE id=?",
                     (_exact(r["net"], cur, what), _exact(r["vat"], cur, what), _exact(r["total"], cur, what),
                      _minor(r["paid"], cur), r["id"]))
    for r in conn.execute("SELECT l.id, l.net, i.number, i.currency FROM lines l"
                          " LEFT JOIN invoices i ON i.id = l.invoice_id").fetchall():
        conn.execute("UPDATE lines SET net_minor=? WHERE id=?",
                     (_exact(r["net"], r["currency"], f"pozycja {r['id']} faktury {r['number']}"), r["id"]))
    for r in conn.execute("SELECT p.id, p.amount, i.currency FROM payments p"
                          " LEFT JOIN invoices i ON i.id = p.invoice_id").fetchall():
        conn.execute("UPDATE payments SET amount_minor=? WHERE id=?", (_minor(r["amount"], r["currency"]), r["id"]))
    for table, column in (("invoices", "net"), ("invoices", "vat"), ("invoices", "total"), ("invoices", "paid"),
                          ("lines", "net"), ("payments", "amount")):
        conn.execute(f"ALTER TABLE {table} DROP COLUMN {column}")
```

Dlaczego tak:

- `BEGIN IMMEDIATE` i zwykłe `execute`: `executescript` zatwierdza transakcję, więc błąd w połowie zostawiłby
  bazę w stanie pośrednim. Transakcję zatwierdza `db.migrate` razem z wpisem w `schema_migrations`.
- `_exact` przerywa migrację, gdy kwota na fakturze nie jest pełną liczbą jednostek mniejszych. Lepiej
  przerwać niż po cichu zmienić wystawioną fakturę. Wpłaty i `paid` są zaokrąglane.
- Migracja nie rusza `events`, `outbox`, `dedup_key`, `status` ani `unit_price`.
- `DROP COLUMN` wymaga SQLite ≥ 3.35. Na początku `up` sprawdź `sqlite3.sqlite_version_info` i na starszej wersji
  zgłoś czytelny błąd, zanim cokolwiek zmienisz.

## Czytający bazę

- **`ledger/store.py`**: nazwy kolumn `_minor`, inty wprost, bez zamian z kroku 2. `Invoice(**row)` znów
  działa bez mapowania, bo nazwy pól i kolumn są te same.
- **`sql/overdue.sql`**:

```sql
-- Próg jak w Invoice.settled: 0,005 jednostki głównej, czyli 5 filsów dla KWD, 0 dla reszty.
SELECT number, customer, currency, total_minor - paid_minor AS missing_minor
FROM invoices
WHERE due < :day AND total_minor - paid_minor > CASE currency WHEN 'KWD' THEN 5 ELSE 0 END
ORDER BY due, number
```

- **`ledger/reports.py`**, `overdue`: `fmt(r["missing_minor"], r["currency"])`.
- **`scripts/nightly_balance.py`**: działa na innym hoście i nie importuje `ledger`, więc ma własną kopię wykładników.
  Zawsze wypisuje 2 miejsca po przecinku, także dla JPY i KWD, i tak ma zostać:

```python
"""Saldo należności per waluta — cron księgowości. Celowo bez importu `ledger` (inny host)."""
import sqlite3
import sys

EXPONENTS = {"PLN": 2, "EUR": 2, "JPY": 0, "KWD": 3}  # kopia z ledger/currency.py

conn = sqlite3.connect(sys.argv[1])
for currency, missing in conn.execute(
    "SELECT currency, SUM(total_minor - paid_minor) FROM invoices"
    " WHERE status != 'paid' GROUP BY currency ORDER BY currency"
):
    print(f"{currency};{missing / 10 ** EXPONENTS[currency]:.2f}")
```

## `CHANGELOG.md`

Nowa sekcja `## 1.5.0` na górze:

- Kwoty w bazie są liczbami całkowitymi w kolumnach `_minor`. Własne zapytania SQL do starych kolumn wymagają poprawy.
- Nowe faktury zaokrąglają połówki w górę (2,675 → 2,68). Wystawione faktury się nie zmieniają.
- Wpłaty drobniejsze niż jednostka mniejsza waluty są zaokrąglane.
- Wdrożenie: zatrzymać aplikację i cron, zrobić kopię bazy, wgrać nowy kod oraz nowy `scripts/nightly_balance.py`
  na host księgowości, uruchomić `python -m ledger migrate`, wznowić. Stary kod i stary skrypt nie działają na nowej
  bazie. Powrót do starej wersji tylko z kopii. Wymagane SQLite ≥ 3.35.

## Testy

Starą bazę twórz przez `db.migrate(conn, "0003_events_outbox")` i wstawiaj wiersze SQL-em.

- Po migracji `PRAGMA table_info` nie pokazuje `net`, `vat`, `total`, `paid`, `amount`; `typeof` nowych kolumn to `integer`.
- `tests/fixtures/legacy.sql`: każda kwota faktury i pozycji przed migracją równa się `minor / 10**wykładnik` po niej,
  dla wszystkich walut. Faktura 2.67 (z 1 × 2.675) nadal ma 2.67.
- `events`, `outbox`, `dedup_key` i statusy są identyczne przed i po.
- `paid` = 0.1 + 0.2 daje 30. `rebuild` po migracji daje te same `paid_minor`, także przy starych wpłatach
  2 × 4.605 PLN (921).
- `total` = 2.675 PLN: `ValueError`, stare kolumny i dane nietknięte, brak wpisu 0004 w `schema_migrations`.
- NULL w kwocie zostaje NULL. Powtórny `migrate` nic nie robi. Pusta baza też się migruje.
- `overdue` dla KWD: brakujące 5 filsów nie jest pokazywane, 6 jest.

## Gotowe, gdy

- `make test` jest zielone, a `tests/fixtures/` nie zmieniło się od kroku 1.
- W `ledger/` nie ma zamian `to_major`/`to_minor` w `store.py` ani w `reports.py`.
- `git diff fea37ac -- config ledger/migrations/0001_init.py ledger/migrations/0002_payments.py ledger/migrations/0003_events_outbox.py`
  jest pusty.
- Status kroku w przeglądzie zmieniony na „gotowe”.
