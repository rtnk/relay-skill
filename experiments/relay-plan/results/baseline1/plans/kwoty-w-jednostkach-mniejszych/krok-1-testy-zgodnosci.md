# Krok 1: testy utrwalające obecne wyjścia

Najpierw przeczytaj [README.md](README.md). Nie zmieniaj nic w `ledger/`, `scripts/`, `sql/`, `config/`.

## Do zrobienia

1. **`tests/golden/legacy.sql`**: zrzut (`conn.iterdump()`) bazy zbudowanej obecnym kodem przez API i import bankowy,
   po migracjach 0001–0003. Zawartość:
   - faktury we wszystkich czterech walutach, w statusach `issued`, `to_approve`, `partial`, `paid`,
     z terminami przed i po dniu użytym w `overdue`;
   - PLN 1 × 2.675 z zapisaną sumą 2.67 (po zmianach musi zostać 2.67);
   - PLN 1000 × 0.0375 ze stawką VAT 0.23;
   - KWD 1.005 z wpłatą 1.0 (saldo 0.005, status `paid`);
   - nieopłacone KWD o łącznym saldzie 1.015 (nightly drukuje `1.01`);
   - wpłaty przez API i z wyciągu, w tym w zapisie `1 234,50`; niewysłane wpisy w outboksie.
2. **`tests/golden/bank.csv`**: wyciąg powtarzający wpłaty już obecne w `legacy.sql` oraz jedna nowa.
3. **`tests/test_golden.py`**: test wczytuje `legacy.sql` do pliku w `tmp_path`, wywołuje `db.migrate(conn)` (dziś nic
   nie robi, od kroku 4 uruchomi migrację), wykonuje scenariusz i porównuje **surowe teksty** z
   `tests/golden/expected.json`. Nie porównuj sparsowanego JSON-a, bo `20 == 20.0`. Scenariusz:
   - na danych wczytanych: GET każdej faktury, `late-fee` każdej, `report monthly`, `report vat`, `overdue`,
     `outbox`, `scripts/nightly_balance.py`;
   - potem: `import-bank` (wynik `1`, drugi raz `0`), POST faktur we wszystkich walutach (także z całkowitymi
     `qty` i `unit_price` oraz z kwotą równą `auto_approve_limit` i tuż nad nim), ich GET, POST wpłat (całkowita
     `24`, ułamkowa, dopłata do pełna), 404;
   - ponownie wszystkie odczyty, `rebuild` i jeszcze raz odczyty.

   Polecenia CLI i skrypt uruchamiaj jako podprocesy (`sys.executable`, `cwd` = katalog repo, env `LEDGER_ENV=test`,
   `LEDGER_DB`). Przed podprocesem zatwierdź transakcję.
4. **Własny config operatora**, osobny test z wzorcem w tym samym pliku: `LEDGER_CONFIG` w podprocesie lub monkeypatch
   `settings.CONFIG_DIR` (jest czytany przy imporcie). Raport z kolumnami
   `["number","id","status","net","vat","balance"]`, `late_fee_min: 3` (int), `auto_approve_limit: 99.999`.

`expected.json` wygeneruj raz, obecnym kodem. Generowanie nie może się włączać samo przy zwykłym `make test`.

W scenariuszu nie używaj przypadków z listy „Dopuszczone różnice” w README ani **nowych** faktur z połówką na pozycji.
Wzorce mają przejść bez zmian przez kroki 3 i 4. Wyjątek: `late-fee` JPY przy minimum 2.5 (`2.0`) ma być we wzorcu.

## Gotowe, gdy

- `make test` zielone, dwukrotnie z rzędu; `git status` pokazuje zmiany tylko w `tests/` i odhaczony krok w README planu;
- w `expected.json` widać `"net": 20` i `"net": 20.0`, `{"late_fee": 3}`, `{"late_fee": 2.0}` oraz `KWD;1.01`.
