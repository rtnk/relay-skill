# Krok 1: testy wzorcowe

Najpierw przeczytaj `kwoty-minor-00-przeglad.md`.

**Cel:** utrwalić obecne wyjścia programu, zanim zmieni się kod. Ten sam test, bez zmian wzorca,
ma przejść po krokach 2 i 3. Nie zmieniaj niczego w `ledger/`, `sql/`, `scripts/` ani `config/`.

## Co powstaje

1. `tests/fixtures/legacy.sql` — zrzut (`conn.iterdump()`) bazy utworzonej obecnym kodem przez API i import.
   Musi być tekstowy: `*.db` jest w `.gitignore`. Zrzut zawiera `schema_migrations` z wpisami 0001–0003,
   więc po kroku 3 `migrate` naprawdę go zmigruje.
2. `tests/fixtures/statement.csv` — wyciąg do importu.
3. `tests/fixtures/golden.txt` — zapis wszystkich wyjść scenariusza.
4. `tests/test_golden.py` — wczytuje zrzut do pliku w `tmp_path`, wykonuje scenariusz, porównuje z
   `golden.txt` co do bajtu.

Wzorzec wygeneruj kodem sprzed zmian (commit `fea37ac`) i przejrzyj ręcznie.

## Dane w zrzucie

- Faktury w PLN, EUR, JPY i KWD, terminy przed i po 2026-01-20, statusy `issued`, `to_approve`,
  `partial`, `paid`, także nadpłata.
- Faktura 1 × 2.675 PLN, VAT 0: stary kod zapisał 2.67 i tak ma zostać.
- Pozycja 1000 × 0.0375.
- KWD z saldem dokładnie 0.005 po wpłacie (status `paid`). Dobierz kwoty tak, by float `total - paid` nie
  przekraczał 0.005, bo `overdue` porównuje bez zaokrąglenia (10.005 − 10.0 przekracza).
- Wpłaty przez API i z wyciągu, w tym z separatorem tysięcy (`1 234,50`) i całkowita (`100`).
- Niewysłane webhooki w `outbox` (powstają same).

## Scenariusz testu

1. `python -m ledger migrate` na pliku bazy (podproces). Stdout jest pusty.
2. Odczyty: `GET` każdej faktury i jej `late-fee`; polecenia `report monthly`, `report vat`,
   `overdue 2026-01-20`, `outbox`; `scripts/nightly_balance.py`.
3. Zapisy: nowe faktury w każdej walucie, wpłaty przez API, import `statement.csv` częściowo pokrywającego
   się ze starymi wpłatami, potem jeszcze raz (za drugim razem 0).
4. `rebuild`, a po nim ponownie wszystkie odczyty z punktu 2.
5. Na końcu `type, data` z `events` i `dedup_key` z `payments`, po `id`.

Zapisuj surowe odpowiedzi `api.handle` (status i tekst), nie sparsowany JSON. Różnica `20` a `20.0` ma znaczenie:
przy całkowitych `qty` i `unit_price` odpowiedź POST podaje `net` pozycji jako `20`, a GET jako `20.0`.
Ujmij oba przypadki oraz pozycję z ceną ułamkową.

W podprocesach ustaw `LEDGER_ENV=test` i `LEDGER_DB`, usuń `LEDGER_WEBHOOK_SECRET` i `LEDGER_CONFIG`.

## Czego nie umieszczać we wzorcu

Te przypadki celowo się zmienią (testują je kroki 2 i 3):

- nowe faktury z połówką jednostki mniejszej (np. 1 × 2.675 w PLN),
- wpłaty drobniejsze niż jednostka mniejsza waluty,
- sumy wpłat z szumem float (0.1 + 0.2). Dla każdej faktury sprawdź, że `paid` w JSON jest zapisane czysto.

Test nie może sięgać do kolumn z kwotami ani atrybutów modeli — te nazwy się zmienią.

## Gotowe, gdy

- `make test` jest zielone, również przy powtórnym uruchomieniu.
- `git diff fea37ac -- ledger sql scripts config` jest pusty.
- Status kroku w przeglądzie zmieniony na „gotowe”.
