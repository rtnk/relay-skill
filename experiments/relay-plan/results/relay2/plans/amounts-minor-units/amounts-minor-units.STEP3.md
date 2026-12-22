# Handoff: krok 3 — migracja bazy

Handoff: szkic
Plan: [`amounts-minor-units.md`](amounts-minor-units.md) — przeczytaj: Cele, Decyzje, Kolejność prac, Poza zakresem, Środowisko i pułapki, oraz: Co musi zostać zachowane, Problemy, Weryfikacja, Zmiany tymczasowe.
Poprzednie kroki (tylko w razie potrzeby): [`STEP2`](amounts-minor-units.STEP2.md), [`STEP1`](amounts-minor-units.STEP1.md)
Artefakty: [`artifacts/`](artifacts/) — wyjściowe bez sufiksu, po kroku K `*_stepK.*`
Skille do załadowania: brak

## Stan repozytorium

- Gałąź: `<uzupełnia krok 2>` · HEAD: `<sha>` · zapisano: <data>
- Niezacommitowane: <uzupełnia krok 2>

## Cel

`python -m ledger migrate` przenosi istniejącą bazę na kolumny INTEGER `*_minor` bez zmiany kwot, a kod, `sql/overdue.sql` i skrypt nocny czytają tylko nowe kolumny. Konwersje tymczasowe z kroku 2 usunięte. Testy złote przechodzą bez zmian wzorców.

## Poza zakresem tego kroku

- Edycja migracji 0001–0003, treści `events` i `outbox`, wartości `dedup_key` — nigdy.
- Ponowna wycena istniejących faktur — nigdy; 2.675 zapisane jako 2.67 zostaje 267.
- Migracja w dół — poza planem.

## Stan po kroku 2

<Uzupełnia sesja kroku 2: gdzie są konwersje tymczasowe, ostateczne nazwy funkcji, odpowiedzi na Q1–Q3.>

## Pliki i symbole

- `ledger/migrations/0004_amounts_minor.py` → `up(conn)` (nowy):
  - `invoices`: `net_minor, vat_minor, total_minor INTEGER`, `paid_minor INTEGER DEFAULT 0`; `lines.net_minor INTEGER` (`qty, unit_price, vat_rate` zostają `REAL`); `payments.amount_minor INTEGER`. Reszta kolumn, `UNIQUE`, `REFERENCES`, `id` jak w 0001/0002.
  - Waluta dla `lines` i `payments` pochodzi z faktury (`invoice_id`). Wykładniki `{"PLN": 2, "EUR": 2, "JPY": 0, "KWD": 3}` skopiowane do migracji (D9).
  - Przeliczanie w Pythonie przez `Decimal(repr(x))`, nie `CAST(total * 100 AS INTEGER)`, który obcina (np. 0.29 * 100 = 28.999…). NULL zostaje NULL.
  - `net, vat, total, lines.net`: muszą być dokładne, inaczej wyjątek z numerem faktury (D8). `paid`, `amount`: najpierw `quantize` do wykładnik + 6 miejsc (usuwa szum float), potem `ROUND_HALF_UP`. `paid_minor` licz ze starego `paid`, **nie** z sumy zaokrąglonych wpłat — tak wychodzi zgodnie z `rebuild`.
  - Transakcja: `conn.execute("BEGIN IMMEDIATE")`, pojedyncze `execute` (**nie `executescript`** — commituje), `rollback` i ponowne zgłoszenie wyjątku przy błędzie. Commit robi `ledger/db.py` → `migrate`, razem z wpisem do `schema_migrations`.
  - Niczego nie wypisuj: wyjście `migrate` jest dziś puste i takie ma zostać.
- `ledger/store.py`: kolumny `*_minor` w `INSERT`/`UPDATE`; usuń konwersje; `_load` może wrócić do `Invoice(**wiersz)`, bo nazwy kolumn i pól znów się zgadzają.
- `sql/overdue.sql`: `total_minor - paid_minor AS missing`, warunek `> 0`; tolerancję KWD stosuje `ledger/reports.py` → `overdue` (z kroku 2). `ORDER BY due, number` bez zmian.
- `ledger/reports.py` → `overdue`: usuń tymczasowe `to_minor`.
- `scripts/nightly_balance.py`: `SUM(total_minor - paid_minor)`, własna mapa wykładników (nie może importować `ledger`), wydruk `f"{missing / 10**wykładnik:.2f}"` — zawsze 2 miejsca, także JPY i KWD; to formatowanie dozwolone w D2.
- `CHANGELOG.md`: sekcja `## 1.5.0` nad `1.4.0` — kwoty w bazie w jednostkach mniejszych; zaokrąglanie połówek w górę na nowych fakturach i w `late_fee`; różnice z „Akceptowane różnice”; instrukcja wdrożenia: zatrzymać zapisy, zrobić kopię bazy, wdrożyć kod, `migrate`, **równocześnie podmienić `nightly_balance.py` na hoście księgowości** (stara wersja nie zadziała na nowej bazie i odwrotnie); powrót tylko z kopii. Własne zapytania SQL operatorów wymagają nowych nazw kolumn.

## Warunki konieczne

- Wzorce z kroku 1 bez zmian; `events`, `outbox`, `payments.dedup_key` identyczne przed i po migracji — porównanie wierszy w teście.
- Test zgodności mapy wykładników: `ledger/currency.py`, migracja i skrypt nocny (skrypt wykonuje się przy imporcie — sprawdzaj wynikiem dla każdej waluty przez `subprocess`).

## Kroki

1. Napisz migrację, przełącz `store`, SQL i skrypt w tej samej sesji: osobno nie działają.
2. Usuń konwersje tymczasowe i wyczyść „Zmiany tymczasowe” w planie.
3. Testy migracji:
   - `legacy.sql` i nowa baza: schemat i `typeof` = `integer`, każda kwota równa starej; drugie `migrate` nic nie zmienia;
   - `legacy_edge.sql`: 0.1 + 0.2 → 30; 2.67 → 267; wpłata 10.005 → `amount_minor` 1001 i `paid_minor` 1001; `rebuild` po migracji niczego nie zmienia w `paid_minor`;
   - historia mieszana: wpłaty przed migracją i po niej, potem `rebuild` → te same `paid` i status;
   - import wyciągu sprzed migracji → `0`;
   - błąd (ręcznie wpisane `total` = 1.234 PLN; osobno nieznana waluta): wyjątek, stare tabele i dane bez zmian, brak `0004` w `schema_migrations`; po poprawieniu danych `migrate` przechodzi.
4. `CHANGELOG.md`, testy, weryfikacja.

## Weryfikacja

- [ ] `make test` zielone; `git diff` nie obejmuje wzorców z kroku 1 ani migracji 0001–0003.
- [ ] Wszystkie wiersze tabeli „Weryfikacja” w planie, z wynikami w „Przebieg”.
- [ ] `grep -nE 'float|round\(|/ ?10' -r ledger scripts sql` — tylko miejsca z D1/D2.
- [ ] Próba przez CLI: baza utworzona starym kodem (`git worktree add /tmp/old c938e18`), wyjścia poleceń zapisane przed i po `migrate`, `diff` pusty → `artifacts/cli_diff_step3.txt`.
- [ ] „Zmiany tymczasowe” w planie puste, `Status planu: gotowy do review`.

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
