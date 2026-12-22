# Krok 2: obliczenia na liczbach całkowitych

Najpierw przeczytaj [przegląd](00-przeglad.md). Wymaga kroku 1 (`tests/test_compat.py`).

**Cel:** cały kod w `ledger/` operuje na `int` w jednostkach mniejszych, a nowe faktury zaokrąglają połówki
w górę. Schemat bazy jeszcze się nie zmienia: `store.py` tymczasowo przelicza przy odczycie i zapisie.
Nie dodawaj tu pliku migracji i nie zmieniaj `sql/` ani `scripts/`.

## Do zrobienia

**`ledger/currency.py`** — jedyne miejsce przeliczeń:

```python
def dec(value):                 # Decimal(str(value)); przyjmuje int, float, str, Decimal
def round_half_up(value):       # Decimal -> int, ROUND_HALF_UP
def to_minor(amount, currency): # round_half_up(dec(amount).scaleb(exponent(currency)))
def to_major(minor, currency):  # float(Decimal(minor).scaleb(-exponent(currency))) — tylko do JSON
def fmt(minor, currency):       # tekst z int, przez Decimal; JPY bez kropki, KWD 3 miejsca
def paid_tolerance(currency):   # 5 * 10 ** exponent(currency) // 1000
```

**`models.py`** — `Line.net` → `net_minor`; `Invoice.net/vat/total/paid` → `*_minor`; wszystkie `int = 0`.
`balance` → `balance_minor = total_minor - paid_minor`.

**`pricing.py`**
- `price`: netto pozycji = `to_minor(dec(qty) * dec(unit_price), currency)`; VAT pozycji =
  `round_half_up(net_minor * dec(vat_rate))`; reszta to sumy.
- `late_fee`: `max(balance_minor * dec(percent) / 100, dec(min).scaleb(exponent))`, zaokrąglone
  `ROUND_HALF_EVEN` do `int`. API musi też wiedzieć, czy wynik ma być w JSON liczbą całkowitą: tak jest, gdy
  `late_fee_min` w configu jest `int` i minimum jest ściśle większe od opłaty procentowej. Zwróć np. parę
  `(fee_minor, whole)`.

**`service.py`**
- Limit akceptacji: `total_minor <= dec(limit).scaleb(exponent(currency))`, bez zaokrąglania limitu.
- `register_payment` przyjmuje `amount_minor`. Status: `paid`, gdy `balance_minor <= paid_tolerance(currency)`.
- Zdarzenia i webhook: te same klucze (`total`, `amount`), wartości przez `to_major`.

**`webhooks.py`** — `total` i `paid` przez `to_major`. Klucze i parametry `json.dumps` bez zmian.

**`api.py`**
- `_view`: te same klucze i kolejność, kwoty przez `to_major`.
- `net` pozycji jest `int`, gdy `qty` i `unit_price` są `int`, w pozostałych przypadkach float. Po odczycie
  z bazy oba pola są float (kolumny REAL), więc `GET` sam da `20.0`.
- Wpłata: `to_minor(data["amount"], inv.currency)` zamiast `float(...)`.

**`bank_import.py`**
- `parse_amount` zwraca `Decimal`.
- `dedup_key` skraca `f"{number}|{float(amount)}|{paid_on}"`, z kwotą przed zaokrągleniem. To jedyny
  uzasadniony float w tym pliku; dodaj komentarz, dlaczego.
- Kolejność zostaje: klucz, `has_payment`, potem pobranie faktury i `to_minor` w jej walucie.

**`events.py`, `rebuild`**
- Czytaj zdarzenia przez `json.loads(..., parse_float=Decimal)`.
- Sumuj wpłaty każdej faktury jako `Decimal` i zaokrąglij dopiero sumę (`to_minor`). Stare zdarzenia mogą mieć
  ułamki jednostki mniejszej, a zaokrąglanie każdego z osobna rozjechałoby się z `paid` po migracji.
- Status zmieniaj tylko przy `paid_minor != 0`, jak dziś.

**`reports.py`**
- `render`: kolumny `net`, `vat`, `total`, `paid`, `balance` czytaj z pola z sufiksem `_minor` i formatuj przez
  `fmt`. Pozostałe wypisuj bez zmian; nie rozpoznawaj kwot po typie `int`, bo `id` też jest `int`.
  Nagłówek CSV to nazwy z configu.
- `overdue`: tymczasowo `fmt(to_minor(r["missing"], r["currency"]), r["currency"])`.

**`store.py`** — tymczasowo: zapis przez `to_major`, odczyt przez `to_minor` (w `_load` waluta jest w wierszu
faktury). `add_payment` przyjmuje `amount_minor`. Oznacz to komentarzem „do usunięcia w kroku 3”.

**Testy**
- `test_rounding` w `tests/test_ledger.py`: oczekiwane 2.68 zamiast 2.67, popraw też komentarz.
- Nowe testy `currency.py`: wszystkie wykładniki, zero, kwoty ujemne, `to_minor(2.675, "PLN") == 268`.
- Zaokrąglanie VAT pozycji w połówce, np. netto 0.50 × 0.23 = 0.115 → 0.12.
- KWD: saldo 0.005 → `paid`, 0.006 → `partial`.
- Wpłaty 0.1 i 0.2 → `"paid": 0.3`.
- `rebuild` ze starymi zdarzeniami o kwotach 10.005 i 10.005 PLN → `paid` 20.01, nie 20.02.
- Import kwoty `10,50` dla faktury JPY: `paid` 11.0, a klucz policzony z `10.5`.

**`CHANGELOG.md`** — sekcja `## 1.5.0`: nowe faktury zaokrąglają połówki w górę na pozycji; wpłaty dokładniejsze
niż jednostka mniejsza są zaokrąglane; wystawione faktury bez zmian.

## Gotowe, gdy

- `make test` przechodzi, a pliki w `tests/fixtures/` są niezmienione względem kroku 1.
- `grep -rnE "float|round\(" ledger/` pokazuje tylko: `to_major`, `dedup_key`, `parse_float` i pola
  `qty`, `unit_price`, `vat_rate` w `models.py`.
