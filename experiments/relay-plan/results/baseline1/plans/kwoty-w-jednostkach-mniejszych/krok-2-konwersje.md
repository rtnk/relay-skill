# Krok 2: funkcje konwersji

Najpierw przeczytaj [README.md](README.md). Krok tylko dodaje kod; nikt go jeszcze nie używa.

## Do zrobienia

W `ledger/currency.py`, obok istniejących `exponent` i `fmt` (tych na razie nie ruszaj):

| Funkcja | Działanie |
|---|---|
| `to_minor(value, currency, rounding=ROUND_HALF_UP) -> int` | jednostki główne (int, float, str, Decimal) → mniejsze; przez `Decimal(str(value))` |
| `to_decimal(minor, currency) -> Decimal` | mniejsze → główne, dokładnie; do porównań z configiem i opłaty za zwłokę |
| `to_number(minor, currency) -> float` | `minor / 10**wykładnik`; wyłącznie do serializacji (napisz to w docstringu) |
| `fmt_minor(minor, currency) -> str` | tekst z liczbą miejsc wg waluty, bez float |
| `paid_tolerance(currency) -> int` | `5 * 10**wykładnik // 1000` |

Testy w `tests/test_currency.py`:

- `to_minor`: 2.675 PLN → 268, 1.005 PLN → 101, -2.675 PLN → -268, 1000 JPY → 1000, 0.5 JPY → 1, 1.2345 KWD → 1235,
  0.30000000000000004 PLN → 30; z `ROUND_HALF_EVEN` 2.5 JPY → 2;
- `to_number`: `repr` dla 1000 JPY to `1000.0`, dla 2460 PLN `24.6`, dla 1005 KWD `1.005`;
- `fmt_minor`: 0 PLN → `0.00`, -5 PLN → `-0.05`, 1000 JPY → `1000`, 5 KWD → `0.005`;
- `paid_tolerance`: PLN 0, EUR 0, JPY 0, KWD 5;
- pętla po zakresie wartości i wszystkich walutach: `to_minor(to_number(m, c), c) == m`.

## Gotowe, gdy

`make test` zielone, a z kodu produkcyjnego zmieniony jest tylko `ledger/currency.py`.
