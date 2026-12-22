# Handoff: krok 3 — schemat, migracja danych, SQL i skrypt nocny

Handoff: szkic
Plan: [`amounts-minor-units.md`](amounts-minor-units.md) — przeczytaj: Cele, Decyzje, Kolejność prac, Poza zakresem, Środowisko i pułapki, oraz: Co musi zostać zachowane, Problemy, Zmiany tymczasowe, Otwarte pytania.
Poprzednie kroki (tylko w razie potrzeby): [`STEP2`](amounts-minor-units.STEP2.md)
Artefakty: [`artifacts/`](artifacts/) — wyjściowe bez sufiksu, po kroku K `*_stepK.*`
Skille do załadowania: brak

## Stan repozytorium

- (uzupełnia sesja kroku 2)

## Cel

`python -m ledger migrate` przenosi istniejącą bazę na kolumny INTEGER `*_minor` w jednej transakcji i bez zmiany kwot. Cały kod, `sql/overdue.sql` i skrypt nocny czytają nowe kolumny, konwersji tymczasowych nie ma, a operator ma instrukcję w `CHANGELOG.md`.

## Poza zakresem tego kroku

- Edycja migracji `0001`–`0003` — nigdy (`CLAUDE.md`).
- Zmiana treści `events` i `outbox` — nigdy (ślad audytowy, podpisy).
- `lines.unit_price` — zostaje REAL (D1).

## Stan po kroku 2

(uzupełnia sesja kroku 2)

## Pliki i symbole

- Nowy `ledger/migrations/0004_minor_units.py` → `up(conn)`:
  - zaczyna od `conn.execute("BEGIN IMMEDIATE")`; bez `executescript` i bez `commit`, bo zatwierdza `db.migrate` razem z wpisem w `schema_migrations`; przy wyjątku `rollback` i ponowne zgłoszenie;
  - ma własną kopię wykładników walut, żeby nie zależeć od przyszłych zmian w `currency.py`;
  - `ADD COLUMN … INTEGER` (`paid_minor INTEGER DEFAULT 0`), przeliczenie w Pythonie przez `Decimal(str(x))`, `UPDATE`, `DROP COLUMN`;
  - `invoices.net, vat, total, paid`; `lines.net` i `payments.amount` w walucie faktury (`LEFT JOIN` po `invoice_id`); NULL zostaje NULL;
  - `net`, `vat`, `total` i `lines.net` muszą przeliczyć się dokładnie; jeśli nie — wyjątek z numerem faktury i kolumną zamiast cichej zmiany kwoty. `paid` i `amount` zaokrągla half-up (D8);
  - nieznana waluta albo wiersz bez faktury → czytelny wyjątek;
  - nic nie wypisuje.
- `ledger/store.py` → `save_invoice`, `_load`, `add_payment`, `set_paid`: kolumny `_minor`, usunięte konwersje tymczasowe.
- `sql/overdue.sql` i `ledger/reports.py` → `overdue`: SQL zwraca `total_minor - paid_minor AS missing_minor` dla `due < :day` i `> 0`, a Python odsiewa wiersze z `missing_minor <= paid_tolerance(currency)` (P7). Kolejność `ORDER BY due, number` bez zmian.
- `scripts/nightly_balance.py`: `SUM(total_minor - paid_minor)`, własna mapa wykładników, wydruk `f"{minor / 10 ** exp:.2f}"` — zawsze 2 miejsca, także JPY i KWD (P9). Dzielenie do float jest tu celowe: `Decimal` z połówkami w górę dałby dla KWD inny wynik w 5% wartości (5000 na 100 000). Nadal bez importu `ledger`.
- `CHANGELOG.md`, sekcja `## 1.5.0`: nowe nazwy kolumn (ważne dla własnych zapytań SQL operatorów); zatrzymać aplikację i zrobić kopię bazy przed `migrate`; w tym samym oknie zaktualizować `scripts/nightly_balance.py` na hoście księgowości, bo stary nie zadziała z nową bazą, a nowy ze starą; wymagany SQLite ≥ 3.35; powrót tylko przez kopię.

## Warunki konieczne

- Kwoty faktur identyczne przed i po — golden na fixture oraz porównanie w teście wiersz po wierszu.
- Przerwana migracja zostawia bazę w starym stanie i daje się powtórzyć (P10).
- `tests/golden/*` i `tests/fixtures/*` bez zmian.

## Kroki

1. `make test` — potwierdź zielony stan wyjściowy.
2. Migracja, `store.py`, `overdue`, skrypt nocny. Kod i schemat zmieniają się razem, testy będą zielone dopiero po całości.
3. Nowe testy `tests/test_migration.py`; stary schemat zbudujesz przez `db.migrate(conn, "0003_events_outbox")` i `INSERT` w SQL albo z fixture:
   - kolumny i `typeof` (cel 1), zachowane `UNIQUE` i `DEFAULT`;
   - PLN, EUR, JPY, KWD; 1.15 i 4.35; faktura 2.67 zostaje 2.67;
   - `paid` = 0.30000000000000004 → 30; `events` i `outbox` bez zmian;
   - `rebuild` po migracji daje te same `paid_minor` i statusy, co przed nim;
   - błąd w trakcie (np. `lines` bez faktury, w bazie plikowej) → stary schemat, brak wpisu `0004…`; po naprawie danych `migrate` przechodzi;
   - drugie `migrate` nic nie zmienia; pusta nowa baza przechodzi wszystkie migracje;
   - `overdue` dla KWD z niedopłatą 5 i 6 jednostek.
4. Próba całości na pliku: odtwórz fixture do bazy w katalogu tymczasowym, uruchom `python -m ledger migrate`, raporty i skrypt nocny; zapis w `artifacts/migration_rehearsal_step3.txt`.
5. `CHANGELOG.md`; usuń wpisy ze „Zmiany tymczasowe” w planie.

## Weryfikacja

- [ ] `make test` zielone; diff `tests/golden` i `tests/fixtures` od kroku 1 pusty.
- [ ] Cała tabela „Weryfikacja” z planu, wyniki w „Przebieg”.
- [ ] `git diff c938e18 --stat -- ledger/migrations config` pokazuje tylko nowy plik `0004_minor_units.py`.
- [ ] Grep starych nazw w SQL: `grep -nE '\b(net|vat|total|paid|amount)\b' ledger/store.py sql/overdue.sql scripts/nightly_balance.py` — brak odwołań do starych kolumn (wartość statusu `'paid'` jest w porządku).

## Definicja ukończenia

- Build i testy zielone, brak nowych błędów i ostrzeżeń w zmienionych plikach.
- Weryfikacja odhaczona; wyniki, także porażki, zapisane w „Przebieg”.
- Plan zaktualizowany: Kolejność prac, Decyzje, Środowisko i pułapki, Zmiany tymczasowe.
- Handoff kolejnego kroku gotowy albo `Status planu: gotowy do review`.

## Przebieg

<!-- Wypełnia sesja tego kroku na bieżąco, po każdej istotnej zmianie:
- <RRRR-MM-DD> — <co, gdzie (`ścieżka` → `Symbol`)>; <odchylenie | problem + obejście | wynik weryfikacji> -->

---
<!-- relay-footer v1 — kopiuj 1:1, nie edytuj -->
> **Jak realizować ten plik:** skill `relay-step`. Gdyby był niedostępny: realizuj tylko
> zakres kroku; odchylenia zapisuj w „Przebieg”; zmiana zachowania, kontraktu albo istniejących
> testów — najpierw decyzja użytkownika; weryfikuj uruchomieniem, nie deklaracją. Na koniec
> zaktualizuj plan, potem uzupełnij handoff kolejnego kroku (z tą stopką) albo ustaw
> w planie `Status planu: gotowy do review`.
