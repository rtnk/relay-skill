# Kwoty jako liczby całkowite — przegląd

Kwoty są dziś typu float (kolumny REAL). Przechodzimy na int w jednostkach mniejszych waluty
faktury (grosze, centy; JPY ma 0 miejsc po przecinku, KWD 3).

## Kroki

Jedna sesja realizuje jeden krok, po kolei. Przeczytaj ten plik, plik swojego kroku i `CLAUDE.md`.
Po kroku `make test` jest zielone, status w tabeli zmieniony na „gotowe”.

| Krok | Plik | Status |
|---|---|---|
| 1. Testy wzorcowe obecnego zachowania | `kwoty-minor-01-testy-wzorcowe.md` | do zrobienia |
| 2. Int w kodzie i nowe zaokrąglanie, baza po staremu | `kwoty-minor-02-kod.md` | do zrobienia |
| 3. Migracja bazy, SQL, skrypt nocny, changelog | `kwoty-minor-03-baza.md` | do zrobienia |

Na produkcję wchodzi dopiero całość po kroku 3.

## Wymagania

1. Kwoty w bazie są INTEGER, w kolumnach z sufiksem `_minor` (`total` → `total_minor`). Starych kolumn
   z kwotami nie ma.
2. Obliczenia na kwotach nie używają float.
3. Istniejące bazy przechodzą na nowy format przez `python -m ledger migrate`. Kwoty na wystawionych
   fakturach się nie zmieniają: migracja przepisuje zapisane kwoty, niczego nie wycenia od nowa.
4. Nowe faktury: zaokrąglanie na poziomie pozycji (netto i VAT każdej pozycji), połówki zawsze w górę
   (2,675 → 2,68).
5. Poza zaokrąglaniem nic się nie zmienia na zewnątrz: API, webhooki, raporty, wyniki poleceń i skryptów
   są takie same co do bajtu.

## Ustalenia wspólne dla kroków

- **`unit_price`, `qty`, `vat_rate` zostają bez zmian** (REAL, ta sama nazwa). Cena jednostkowa to stawka,
  bywa dokładniejsza niż grosz (0.0375 zł/kWh), więc w groszach się nie zmieści.
  Do obliczeń zamieniamy je na `Decimal(repr(x))`.
- **Kwoty `_minor`**: `invoices.net/vat/total/paid`, `lines.net`, `payments.amount`.
- **JSON na zewnątrz nadal niesie float w jednostkach głównych** (`24.6`, `1000.0`). `minor / 10**wykładnik`
  daje dokładnie ten sam zapis co dotąd. Taka zamiana jest dozwolona tylko przy serializacji.
- **Dziennik zdarzeń (`events.data`) zachowuje format**: `amount` i `total` w jednostkach głównych, także
  w nowych wpisach. Starych wpisów nie zmieniamy (ślad audytowy), a `rebuild` czyta całą historię.
- **`outbox` nietykalny**: treści są podpisane.
- **`payments.dedup_key` nietykalny i liczony tak samo**: z zapisu float kwoty w jednostkach głównych
  *przed* zaokrągleniem (`4,60` → `4.6`, `100` → `100.0`). Inaczej nakładające się wyciągi
  zaksięgują stare wpłaty drugi raz.
- **`config/*.json` nietykalne**, operatorzy mają własne wersje. Nazwy kolumn raportów zostają (`total`, nie
  `total_minor`), a `auto_approve_limit` i `late_fee_min` są w jednostkach głównych, w każdej walucie.
- **Próg „zapłacone”** to dziś saldo ≤ 0.005 jednostki głównej: 0 dla PLN/EUR/JPY, ale 5 filsów dla KWD.
  Zostaje.
- **Odsetki (`late_fee`) zaokrąglamy jak dotąd**, bo wymaganie 4 dotyczy tylko nowych faktur. Liczymy w
  `Decimal`, a sam wynik zaokrąglamy przez `round(float(...), cyfry)`. Połówki w górę zmieniłyby
  opłatę np. od salda 167,00 zł i domyślne minimum w JPY (2 → 3).
- **„W górę” dla kwot ujemnych** to `ROUND_HALF_UP`, czyli od zera (−2,675 → −2,68): korekta znosi się
  z fakturą.
- **Wpłata drobniejsza niż jednostka mniejsza** (4,605 PLN; 100,5 JPY) jest zaokrąglana do niej, połówki
  w górę.

Dopuszczalne różnice względem starej wersji: skutki zaokrąglania z wymagania 4, zaokrąglenie takich wpłat
oraz zniknięcie szumu float (`paid` 0.30000000000000004 → 0.3). Przy KWD i nietypowym
`late_fee_percent` odsetki liczone w `Decimal` mogą na połówkach różnić się o 1 jednostkę mniejszą.
Każda inna różnica jest błędem.
