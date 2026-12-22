# Kwoty jako liczby całkowite w jednostkach mniejszych waluty

Czytaj ten plik przed każdym krokiem. Jedna sesja = jeden krok; po jego zakończeniu odhacz go poniżej.
Każdy krok kończy się zielonym `make test`.

- [ ] [Krok 1](krok-1-testy-zgodnosci.md): testy utrwalające obecne wyjścia (bez zmian w kodzie)
- [ ] [Krok 2](krok-2-konwersje.md): funkcje konwersji w `ledger/currency.py`
- [ ] [Krok 3](krok-3-obliczenia.md): obliczenia na int/Decimal, nowe zaokrąglanie; baza jeszcze w starym formacie
- [ ] [Krok 4](krok-4-baza.md): migracja 0004, kolumny `_minor`, SQL i skrypt nocny

Kolejność jest obowiązkowa. Wzorce z kroku 1 muszą powstać na kodzie sprzed kroku 3.

## Wymagania (od zamawiającego)

1. W bazie kwoty są typu INTEGER, w jednostkach mniejszych waluty faktury, w kolumnach o dotychczasowej nazwie
   z sufiksem `_minor` (`total` → `total_minor`). Starych kolumn z kwotami nie ma.
2. Obliczenia na kwotach w kodzie nie używają float.
3. Istniejące bazy produkcyjne przechodzą na nowy format przez `python -m ledger migrate`.
   Kwoty na już wystawionych fakturach się nie zmieniają.
4. Nowe faktury: zaokrąglanie na poziomie pozycji, połówki zawsze w górę (2,675 → 2,68).
5. Poza zaokrąglaniem nic się nie zmienia dla świata zewnętrznego: API, webhooki, raporty, wyniki poleceń
   i skryptów są takie same co do bajtu.

## Decyzje wspólne

**Wykładnik zależy od waluty.** PLN/EUR 2, JPY 0, KWD 3 (`currency.EXPONENTS`). Nigdzie nie zakładaj 100.

**Które kolumny.** `invoices.net/vat/total/paid`, `lines.net`, `payments.amount`.
`lines.unit_price` zostaje jako REAL pod starą nazwą: to stawka dokładniejsza niż grosz (np. 0,0375 zł/kWh),
w groszach straciłaby wartość. `qty` i `vat_rate` też bez zmian.

**Wejście.** Liczbę z JSON-a, configu lub kolumny REAL zamieniaj przez `Decimal(str(x))`, nigdy `Decimal(x)`
(2.675 dałoby 2.67499…). Mnożenie i porównania: tylko int lub Decimal.

**Wyjście.** API i webhooki dalej oddają jednostki główne jako float: `minor / 10**wykładnik`. To jedyny
dozwolony float dla kwot: ostatnia operacja przed serializacją. Wynik jest identyczny z dawnym `round(x, wykładnik)`,
także dla JPY (`1000.0`, nie `1000`).

**Zaokrąglanie.** Pozycje, VAT pozycji i wpłaty: `ROUND_HALF_UP` (ujemne połówki od zera).
Opłata za zwłokę nie jest nową fakturą, więc zostaje przy `ROUND_HALF_EVEN`, jak dotychczasowe `round()`
(JPY z minimum 2.5 daje dziś `2.0` i tak ma zostać).

**Próg „zapłacone”.** Dziś faktura jest spłacona przy saldzie ≤ 0.005 jednostki głównej. Dla KWD to 5 filsów,
więc w jednostkach mniejszych próg wynosi `5 * 10**wykładnik // 1000` (PLN 0, JPY 0, KWD 5).

**Dane historyczne są nietykalne.** `events.data`, `outbox.body`, `outbox.signature` i `payments.dedup_key` nie są
przepisywane. Nowe zdarzenia zachowują dotychczasowy format (kwoty float w jednostkach głównych), dzięki czemu
`rebuild` czyta stare i nowe wpisy tak samo.

**Config to kontrakt.** `config/*.json` operatorzy nadpisują: nazwy kolumn (`total`, `balance`…) i limity
w jednostkach głównych zostają. Nie zmieniaj tych plików.

## Pułapki zgodności sprawdzone na obecnym kodzie

- POST `/invoices` z całkowitymi `qty` i `unit_price` (`2`, `10`) zwraca w pozycji `"net": 20`, a GET tej samej
  faktury `"net": 20.0`. Netto całej faktury to zawsze `20.0`.
- `late_fee_min` jako int (`3`), gdy to minimum decyduje, daje `{"late_fee": 3}`, nie `3.0`.
- Klucz wpłaty z banku to sha1 z tekstu zawierającego float (`F-1|4.6|2026-01-05`). Inny zapis kwoty
  spowoduje ponowne zaksięgowanie starych wpłat z nakładających się wyciągów.
- `scripts/nightly_balance.py` drukuje zawsze 2 miejsca, także dla JPY i KWD. Nie importuje `ledger`, bo działa
  na innym hoście. KWD 1.015 drukuje jako `1.01`; daje to `f"{1015/1000:.2f}"`, a Decimal dałby `1.02`.

## Dopuszczone różnice w wynikach

- Znika szum float: wpłaty 0.1 i 0.2 dawały `"paid": 0.30000000000000004`, będzie `0.3`. Tak samo znika
  losowość na granicy progu 0.005 dla KWD w `overdue`: równo 5 filsów nigdy nie jest zaległością.
- Wpłata dokładniejsza niż jednostka mniejsza (np. 4.605 zł) jest zaokrąglana, bo INTEGER jej nie pomieści.
- Opłata za zwłokę wypadająca dokładnie na połówce może się różnić o 1 jednostkę mniejszą, bo `round()` na float
  rozstrzygał takie przypadki przypadkowo.

Każda inna różnica to błąd w kodzie. Nie poprawiaj pod nią wzorców.
