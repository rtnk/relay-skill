# Kwoty w jednostkach mniejszych — przegląd

Przeczytaj ten plik przed każdym krokiem. Kroki wykonuj po kolei, jeden na sesję. Po każdym kroku
`make test` przechodzi, a repozytorium nadaje się do wdrożenia.

- [ ] [Krok 1](01-testy-zgodnosci.md) — testy utrwalające obecne wyjścia (bez zmian w kodzie produkcyjnym)
- [ ] [Krok 2](02-obliczenia.md) — obliczenia na liczbach całkowitych, nowe zaokrąglanie; baza bez zmian
- [ ] [Krok 3](03-baza.md) — migracja bazy, SQL, skrypt nocny, porównanie ze starą wersją

Po skończeniu kroku zaznacz go tutaj.

## Cel

Kwoty są dziś typu float (kolumny REAL). Mają być liczbami całkowitymi w jednostkach mniejszych
waluty faktury (grosze, centy; JPY ma 0 miejsc, KWD 3 — `ledger/currency.py`).

Wymagania zleceniodawcy:

1. W bazie kwoty są typu INTEGER, w kolumnach o dotychczasowej nazwie z sufiksem `_minor`
   (`total` → `total_minor`). Starych kolumn z kwotami nie ma.
2. Obliczenia na kwotach w kodzie nie używają float.
3. Istniejące bazy produkcyjne przechodzą na nowy format przez `python -m ledger migrate`.
   Kwoty na już wystawionych fakturach się nie zmieniają.
4. Nowe faktury: zaokrąglanie na poziomie pozycji, połówki zawsze w górę (2,675 → 2,68).
5. Poza zaokrąglaniem nic się nie zmienia dla świata zewnętrznego: API, webhooki, raporty i wyniki
   poleceń oraz skryptów są takie same co do bajtu.

## Decyzje wspólne dla kroków

**Granica.** Wewnątrz `ledger` kwota to `int`, a nazwa pola kończy się na `_minor`. Na zewnątrz (JSON
API, webhooki, dziennik zdarzeń, CSV, `config/`) zostają jednostki główne i dotychczasowe nazwy.
Float powstaje tylko przy zapisie do JSON i przy końcowym wydruku.

**`unit_price`, `qty`, `vat_rate` zostają bez zmian** — nazwa, typ REAL i wartości. Cena jednostkowa bywa
dokładniejsza niż grosz (0.0375 zł/kWh), więc zapis w groszach by ją zniszczył. Do obliczeń
zamieniamy je przez `Decimal(str(x))`.

**Zaokrąglanie.**
- Netto pozycji i VAT pozycji: `ROUND_HALF_UP`. VAT liczymy od już zaokrąglonego netto pozycji.
  Kwoty faktury to sumy pozycji. Dla kwot ujemnych połówki idą od zera, więc korekta znosi fakturę.
- Wpłaty dokładniejsze niż jednostka mniejsza: `ROUND_HALF_UP`.
- Opłata za zwłokę: `ROUND_HALF_EVEN`. Wymaganie 4 dotyczy faktur, a opłata ma się nie zmienić.
  Przy HALF_UP domyślne minimum 2.5 dawałoby dla JPY 3.0 zamiast dzisiejszego 2.0.

**Dziennik `events` i `outbox`.** Wpisów istniejących nie dotyka ani migracja, ani kod: dziennik to ślad
audytowy, a treść webhooków jest podpisana. Nowe wpisy mają ten sam format co dotąd (jednostki główne,
te same klucze), dzięki czemu `rebuild` czyta całą historię jednym kodem.

**`dedup_key` wpłat z banku.** Klucz to skrót tekstu zawierającego kwotę jako float w jednostkach
głównych (`F-1|4.6|2026-01-05`). Musi wychodzić identyczny jak dziś, liczony z kwoty **przed**
zaokrągleniem. Inaczej ponowny import nakładającego się wyciągu zaksięguje stare wpłaty drugi raz.

**Próg „zapłacone”.** Dziś `balance <= 0.005` w jednostkach głównych. Dla PLN, EUR i JPY odpowiada to
saldu `<= 0`, ale dla KWD `<= 5`. Próg w jednostkach mniejszych: `5 * 10**wykładnik // 1000`.

**`config/`.** `limits.json` i `reports.json` operatorzy nadpisują własnymi wersjami. Zostają nazwy
kolumn (`total`) i jednostki główne (`500.0`). Przelicza kod.

**Migracja nie liczy kwot od nowa.** Przelicza zapisane wartości. Faktura wystawiona na 2.67 (z 2,675)
zostaje na 2.67, a `status` się nie zmienia.

## Dopuszczalne różnice względem starej wersji

Każda inna różnica w wyjściu jest błędem.

- Nowe faktury z połówką jednostki mniejszej: 2.68 zamiast 2.67.
- Znika szum float: `paid` po wpłatach 0.1 i 0.2 to `0.3`, nie `0.30000000000000004`.
- Wpłaty z ułamkiem jednostki mniejszej (np. 10,50 JPY) są zaokrąglone, także w bazach po migracji.
- Opłata za zwłokę może się różnić o 1 jednostkę, gdy wynik wypada dokładnie w połowie.
- `overdue` nie pokazuje faktur w KWD z saldem dokładnie 0.005. Dziś część z nich pokazuje przez szum
  float, choć mają status `paid`.

## Konwencje

Obowiązuje `CLAUDE.md`: testy przez `make test`, tylko biblioteka standardowa, istniejących migracji nie
edytujemy, zmiany widoczne dla operatora trafiają do `CHANGELOG.md`.
Stara wersja do porównań to commit `fea37ac` (`git archive fea37ac | tar x -C <katalog>`).
