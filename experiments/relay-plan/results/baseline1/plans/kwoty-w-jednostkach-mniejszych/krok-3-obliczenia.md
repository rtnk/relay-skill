# Krok 3: obliczenia bez float

Najpierw przeczytaj [README.md](README.md). Wymaga kroków 1 i 2.

Po tym kroku cały kod w pamięci liczy na int (jednostki mniejsze) i Decimal, a baza nadal ma stare kolumny REAL.
Konwersja na styku z bazą siedzi tylko w `store.py` i zniknie w kroku 4. Nie zmieniaj migracji, `sql/` ani `scripts/`.

## Do zrobienia

- **`models.py`**: `Line.net` → `net_minor: int`; `Invoice.net/vat/total/paid` → `*_minor: int`, domyślnie 0;
  `balance` → `balance_minor` = `total_minor - paid_minor`. Bez aliasów o starych nazwach.
  `qty`, `unit_price`, `vat_rate` zostają surowymi wartościami wejściowymi (API musi je oddać bez zmian).
- **`pricing.price`**: `net_minor` pozycji = `to_minor(Decimal(str(qty)) * Decimal(str(unit_price)))`; VAT pozycji
  liczony od zaokrąglonego netto i zaokrąglany osobno na każdej pozycji (jak dziś); sumy faktury to sumy int.
- **`pricing.late_fee`**: procent i minimum z configu przez `Decimal(str(...))`, maksimum na Decimal,
  zaokrąglenie `ROUND_HALF_EVEN`, wynik gotowy do JSON (`to_number`). Jeśli minimum jest **ściśle** większe
  od części procentowej i w configu jest intem, zwróć je bez zmian (`3`, nie `3.0`).
- **`service.py`**: próg auto-akceptacji to `to_decimal(total_minor) <= Decimal(str(limit))`; limitu nie zaokrąglaj
  (operator może mieć 99.999). `register_payment` przyjmuje `amount_minor`. Status `paid`, gdy
  `balance_minor <= paid_tolerance(currency)`. Zdarzenia i webhook dostają kwoty przez `to_number`, pod dotychczasowymi
  kluczami (`total`, `amount`).
- **`api.py`**: `_view` składa te same klucze w tej samej kolejności przez `to_number`. Wyjątek: `net` pozycji jest intem,
  gdy `qty` i `unit_price` są intami (po odczycie z bazy są floatami, więc GET da `20.0` samoczynnie).
  Wpłata: `to_minor(float(data["amount"]), inv.currency)`; `float()` zostaje jako walidacja tego samego wejścia.
- **`webhooks.enqueue`**: `total` i `paid` przez `to_number`; reszta bez zmian.
- **`reports.py`**: nazwy z configu `net`, `vat`, `total`, `paid`, `balance` mapuj na pola `*_minor` i formatuj
  `fmt_minor`; pozostałe kolumny jak dotąd przez `getattr`. Nagłówek CSV bez zmian. Dzisiejszy warunek
  `isinstance(value, float)` przestaje działać: bez mapowania raport wydrukowałby grosze.
  `overdue`: `missing` z SQL (jeszcze REAL) zamień przez `to_minor` i `fmt_minor`.
- **`bank_import.py`**: `parse_amount` zwraca Decimal. Klucz licz z `float(kwota)` **przed** zaokrągleniem do
  jednostek mniejszych, żeby tekst był identyczny z dawnym; zostaw o tym komentarz. Kolejność zostaje:
  najpierw sprawdzenie duplikatu, potem pobranie faktury i `to_minor` w jej walucie.
- **`events.rebuild`**: `json.loads(..., parse_float=Decimal)`; dla każdej faktury sumuj dokładne kwoty, a `to_minor`
  zastosuj raz, na sumie (stare wpisy mogą być dokładniejsze niż grosz). Status zmieniaj tylko przy niezerowej sumie,
  z `paid_tolerance`.
- **`store.py`**: tymczasowo `to_number` przy zapisie i `to_minor` przy odczycie, ze starymi nazwami kolumn.
- Usuń `currency.fmt`, jeśli nikt go nie używa.

## Testy

- `test_rounding` w `tests/test_ledger.py`: oczekiwane 2.68, usuń komentarz „tak liczyliśmy zawsze”.
- Nowe: połówka na netto i na VAT pozycji; wiele pozycji (suma zaokrągleń, nie zaokrąglenie sumy); KWD i JPY;
  wpłaty 0.1 + 0.2 dają `"paid": 0.3`; KWD z saldem 5 filsów ma status `paid`, z 6 `partial`; literalny sha1 klucza
  dla `F-1`, `4,60`, `2026-01-05` (policz go z tekstu `F-1|4.6|2026-01-05`); `rebuild` na wpisach dokładniejszych
  niż grosz.
- `tests/golden/` bez zmian.

## CHANGELOG

Nowa sekcja `## 1.5.0` na górze: nowe faktury zaokrąglają połówki na pozycjach w górę (2,675 → 2,68), wystawione się
nie zmieniają; `paid` w API i webhookach nie ma już szumu typu `0.30000000000000004`; wpłaty dokładniejsze niż
jednostka mniejsza są zaokrąglane.

## Gotowe, gdy

`make test` zielone, `git diff --stat tests/golden` puste, a `grep -nE 'float|round\(' ledger/*.py` pokazuje tylko
typy `qty`/`unit_price`/`vat_rate`, walidację w API, klucz bankowy i `to_number`.
