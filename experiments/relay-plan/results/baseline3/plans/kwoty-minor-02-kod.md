# Krok 2: int w kodzie, baza po staremu

Najpierw przeczytaj `kwoty-minor-00-przeglad.md`. Wymaga gotowego kroku 1 (`tests/test_golden.py`).

**Cel:** modele i obliczenia używają int w jednostkach mniejszych, a nowe faktury zaokrąglają połówki w górę.
Schemat bazy, `sql/` i `scripts/` zostają bez zmian. Zamiana na REAL i z powrotem odbywa się tylko
w `store.py`; usunie ją krok 3.

Poniższy kod sprawdzono na prototypie względem starej wersji.

## `ledger/currency.py`

```python
from decimal import ROUND_HALF_UP, Decimal

EXPONENTS = {"PLN": 2, "EUR": 2, "JPY": 0, "KWD": 3}


def exponent(currency):
    return EXPONENTS[currency]


def to_decimal(value):
    """Dokładna wartość dziesiętna liczby z JSON-a, configu lub bazy (0.0375 -> Decimal("0.0375"))."""
    return value if isinstance(value, Decimal) else Decimal(repr(value))


def to_minor(amount, currency):
    """Kwota w jednostkach głównych -> int w jednostkach mniejszych, połówki w górę."""
    return int(to_decimal(amount).scaleb(exponent(currency)).quantize(Decimal(1), ROUND_HALF_UP))


def to_major(minor, currency):
    """Tylko do serializacji JSON (API, webhooki, zdarzenia). Nie licz na wyniku."""
    return minor / 10 ** exponent(currency)


def fmt(minor, currency):
    digits = exponent(currency)
    return f"{Decimal(minor).scaleb(-digits):.{digits}f}"
```

## `ledger/pricing.py`

```python
from decimal import Decimal

from .currency import exponent, to_decimal, to_minor


def price(invoice):
    """Uzupełnia kwoty na pozycjach i na fakturze."""
    cur = invoice.currency
    net = vat = 0
    for line in invoice.lines:
        line.net_minor = to_minor(to_decimal(line.qty) * to_decimal(line.unit_price), cur)
        net += line.net_minor
        vat += to_minor(Decimal(line.net_minor).scaleb(-exponent(cur)) * to_decimal(line.vat_rate), cur)
    invoice.net_minor, invoice.vat_minor, invoice.total_minor = net, vat, net + vat
    return invoice


def late_fee(invoice, limits):
    digits = exponent(invoice.currency)
    fee = Decimal(invoice.balance_minor).scaleb(-digits) * to_decimal(limits["late_fee_percent"]) / 100
    minimum = limits["late_fee_min"]
    return round(float(fee) if fee >= to_decimal(minimum) else minimum, digits)
```

`late_fee` zwraca kwotę w jednostkach głównych, gotową do JSON. Gdy wygrywa minimum, zwraca wartość z configu
bez zamiany typu: całkowite `3` ma się wypisać jako `3`, nie `3.0`.

## `ledger/models.py`

- `Line.net` → `net_minor: int = 0`. W `Invoice`: `net_minor`, `vat_minor`, `total_minor`, `paid_minor`, wszystkie int.
- `balance` → `balance_minor` = `total_minor - paid_minor`.
- Nowa właściwość `settled`, jedyne miejsce z progiem zapłaty:
  `self.balance_minor * 1000 <= 5 * 10 ** exponent(self.currency)`.

## Pozostałe moduły

- **`service.create_invoice`**: limit porównuj bez zaokrąglania go:
  `inv.total_minor <= to_decimal(limit).scaleb(exponent(inv.currency))`. Zdarzenie zapisuje
  `total=to_major(...)`.
- **`service.register_payment(conn, inv, amount_minor, ...)`**: przyjmuje int. Status z `inv.settled`. Zdarzenie i
  webhook dostają `amount=to_major(...)`.
- **`webhooks.enqueue`**: `total` i `paid` przez `to_major`, klucze bez zmian.
- **`api._view`**: wszystkie kwoty przez `to_major`, `qty`, `unit_price` i `vat_rate` bez zmian. `net` pozycji
  jest intem, gdy `line.qty` i `line.unit_price` są typu `int`, w przeciwnym razie floatem
  (dzisiejsze zachowanie, wzorzec to sprawdza).
- **`api.handle`, wpłata**: `to_minor(float(data["amount"]), inv.currency)`. `float()` zostaje, bo API przyjmuje
  też napisy, np. `"24.60"`.
- **`bank_import`**: `parse_amount` zwraca `Decimal`. Klucz: `f"{number}|{float(amount)}|{paid_on}"`, liczony przed
  zaokrągleniem. Najpierw sprawdź duplikat, potem pobierz fakturę i dopiero w jej walucie wywołaj `to_minor`.
- **`reports.render`**: kolumny `net`, `vat`, `total`, `paid`, `balance` mapuj na atrybuty `*_minor` i formatuj przez
  `fmt`. Pozostałe (np. `id`) wypisuj jak dotąd; samo `isinstance(value, int)` nie wystarczy.
- **`reports.overdue`**: SQL nadal zwraca REAL, więc tymczasowo `fmt(to_minor(r["missing"], cur), cur)`.
- **`store`**: zapis przez `to_major`, odczyt przez `to_minor` w walucie faktury. Nazwy kolumn bez zmian.
- **`events.rebuild`**: sumuj wpłaty dokładnie i zaokrąglij raz, na końcu. Zaokrąglanie każdego zdarzenia
  osobno rozjechałoby się z kwotą `paid`, którą przeniesie migracja:

```python
    invoices = {i.number: i for i in store.all_invoices(conn)}
    paid = dict.fromkeys(invoices, 0)
    for row in conn.execute("SELECT * FROM events ORDER BY id").fetchall():
        data = json.loads(row["data"])
        if row["type"] == "payment_received":
            paid[data["invoice"]] += to_decimal(data["amount"])
    for inv in invoices.values():
        inv.paid_minor = to_minor(paid[inv.number], inv.currency)
        if inv.paid_minor:
            inv.status = "paid" if inv.settled else "partial"
        store.set_paid(conn, inv)
    conn.commit()
```

## Testy

- W `test_rounding` oczekuj 2.68 i usuń komentarz „tak liczyliśmy zawsze”. To jedyny istniejący test, który
  zmienia oczekiwaną wartość.
- Dodaj:
  - połówkę na VAT pozycji oraz fakturę, na której suma zaokrągleń pozycji różni się od zaokrąglenia sumy,
  - połówki w JPY i KWD oraz kwotę ujemną (−2.675 → −2.68),
  - limit: kwota równa limitowi daje `issued`, o grosz wyższa `to_approve`; to samo dla JPY i KWD,
  - odsetki: saldo 167.00 PLN daje tyle co `round(167.0 * 1.5 / 100, 2)`; JPY z minimum 2.5 daje 2.0;
    minimum `3` daje int `3`,
  - KWD: saldo 5 filsów to `paid`, 6 filsów to `partial`,
  - wpłaty 0.1 i 0.2 dają `paid` 0.3, także po `rebuild`,
  - import `4,605` PLN dwa razy: za drugim razem 0, `dedup_key` liczony z `4.605`.

## Gotowe, gdy

- `make test` jest zielone, a `tests/fixtures/` nie zmieniło się.
- `git diff --stat` nie obejmuje `config/`, `sql/`, `scripts/` ani `ledger/migrations/`.
- `grep -nE "float|round\(|0\.005" -r ledger --include=*.py` pokazuje tylko: pola `qty`, `unit_price`, `vat_rate` w
  `models.py`, wynik `late_fee`, parsowanie wpłaty w `api.py` i klucz w `bank_import.py` (plus komentarze).
- Status kroku w przeglądzie zmieniony na „gotowe”.
