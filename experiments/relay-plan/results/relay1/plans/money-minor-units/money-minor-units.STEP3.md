# Handoff: krok 3 — przejście na `_minor`

Handoff: szkic
Plan: [`money-minor-units.md`](money-minor-units.md) — przeczytaj: Cele, Decyzje, Kolejność prac, Poza zakresem, Środowisko i pułapki, oraz: Co musi zostać zachowane, Otwarte pytania (Q1, Q3), Proponowane zmiany, Weryfikacja.
Poprzednie kroki (tylko w razie potrzeby): [`STEP1`](money-minor-units.STEP1.md), [`STEP2`](money-minor-units.STEP2.md)
Artefakty: [`artifacts/`](artifacts/) — wyjściowe bez sufiksu, po kroku K `*_stepK.*`
Skille do załadowania: brak

## Stan repozytorium

(uzupełnia krok 2)

## Cel

Baza trzyma kwoty jako INTEGER w kolumnach `_minor`, kod liczy na intach, stare bazy przechodzą przez `python -m ledger migrate`, a testy kontraktowe z kroku 1 przechodzą bez zmiany oczekiwań.

## Poza zakresem tego kroku

- `lines.unit_price`, `qty`, `vat_rate` — zostają REAL (D2).
- Treść `outbox` i `events` — nietknięta (D3).
- Edycja migracji 0001–0003 — zabroniona w `CLAUDE.md`.

## Stan po kroku 2

(uzupełnia krok 2)

## Pliki i symbole

**Migracja** — `ledger/migrations/0004_amounts_minor.py` → `up(conn)`:

- Kolumny: `invoices.net/vat/total/paid`, `lines.net`, `payments.amount` → `*_minor INTEGER` (`paid_minor` z `DEFAULT 0`). Dla każdej: `ADD COLUMN`, przeliczenie wierszy w Pythonie, `DROP COLUMN`. Waluta pozycji i wpłat pochodzi z faktury (`invoice_id`).
- Konwersja: `Decimal(str(x))` × 10^wykładnik, `ROUND_HALF_UP`. Nie `int(x*100)` (4.6 → 459) i nie stałe ×100 (JPY, KWD). `NULL` zostaje `NULL`.
- Wykładniki i konwersję wpisz w samej migracji, bez importu z `ledger.currency`: migracja ma działać tak samo po przyszłych zmianach kodu.
- Atomowość: zacznij od `conn.execute("BEGIN IMMEDIATE")`, bez `executescript` i bez `commit` w `up` (`db.migrate` dopisze `schema_migrations` i zatwierdzi całość); przy wyjątku `conn.rollback()` i rzuć dalej. Bez tego przerwana migracja zostawia bazę, której nie da się ponowić.
- Kontrola: jeśli `net`, `vat`, `total` lub `lines.net` różni się od wyniku konwersji o więcej niż 1e-6, przerwij wyjątkiem z numerem faktury (cel 3). `paid` i `payments.amount` mogą być dokładniejsze (Q3) — zaokrąglaj.
- Nic nie wypisuje: `migrate` dziś milczy (cel 5). Nie przeliczaj faktur z pozycji (D7).

**Kod:**

- `ledger/models.py`: `Line.net_minor: int = 0`; `Invoice.net_minor/vat_minor/total_minor/paid_minor: int = 0`; właściwość `balance_minor`. Nazwy pól `Invoice` muszą równać się kolumnom (`store._load` → `Invoice(**wiersz)`).
- `ledger/store.py`: `save_invoice`, `_load`, `add_payment`, `set_paid` — nowe kolumny i pola.
- `ledger/pricing.py`: `price` zapisuje inty wprost (znika tymczasowe `to_major`); `late_fee` liczy od `balance_minor`, nadal zwraca wartość główną do JSON (float/int jak w kroku 2).
- `ledger/service.py` → `create_invoice`: limit porównuj jako `Decimal` w jednostkach głównych (`Decimal(total_minor).scaleb(-exponent) <= dec(limit)`); limitu nie zaokrąglaj, operator może mieć 499.995.
- `ledger/service.py` → `register_payment`: przyjmuje `amount_minor`; status wg `balance_minor <= tolerance(waluta)` (D5). Zdarzenia i webhooki dostają `amount=to_major(...)`, `total=to_major(...)`.
- `ledger/currency.py`: `tolerance`, `fmt` na jednostkach mniejszych, np. `f"{Decimal(minor).scaleb(-e):.{e}f}"`.
- `ledger/api.py` → `_view`: klucze i ich kolejność bez zmian, kwoty przez `to_major`; `lines[].net` jako int, gdy `qty` i `unit_price` są intami (przeniesione z `pricing.price`). `handle`: kwotę nadal parsuj przez `float(data["amount"])` (przyjmuje int, tekst, spacje), potem `to_minor(dec(...), waluta)`.
- `ledger/webhooks.py` → `enqueue`: `total`, `paid` przez `to_major`; klucze bez `_minor`.
- `ledger/bank_import.py`: `dedup_key` dalej liczony z tekstu dzisiejszego floata z `parse_amount` (**przed** zaokrągleniem do jednostek mniejszych), np. `P8|1234.5|2026-01-05` → `5a8e7d19c4eeadd0af78189a5ded2446668694c0`. Kolejność: najpierw `has_payment`, potem pobranie faktury i `to_minor`.
- `ledger/events.py` → `rebuild`: sumuj `dec(data["amount"])` w jednostkach głównych na fakturę, a `to_minor` zrób raz na końcu — wtedy wynik zgadza się z migracją `paid`, także dla starych wpłat dokładniejszych niż grosz. Zachowaj warunek `if inv.paid…`: przy sumie 0 status zostaje.
- `ledger/reports.py` → `render`: zbiór nazw kwot `{"net", "vat", "total", "paid", "balance"}` → wartość z `getattr(inv, col + "_minor")` przez `fmt`; pozostałe kolumny (`id`, `status`…) bez formatowania. Nagłówek zostaje taki, jak w konfiguracji.
- `sql/overdue.sql`: `total_minor - paid_minor AS missing`, próg `> CASE currency WHEN 'KWD' THEN 5 ELSE 0 END`, zgodny z `tolerance`.
- `scripts/nightly_balance.py`: bez importu `ledger`; własna kopia wykładników z komentarzem, że musi być zgodna z `ledger/currency.py`; `SUM(total_minor - paid_minor)` i wypis `f"{suma / 10**e:.2f}"` — zawsze 2 miejsca, także JPY i KWD.

**Dokumenty** — `CHANGELOG.md` (sekcja `1.5.0`) i `README.md`:

- kopia zapasowa przed `migrate`, bo nie ma migracji w dół; zatrzymać aplikację na czas migracji,
- `scripts/nightly_balance.py` działa na innym hoście: nową wersję wgrać razem z migracją, stara przestanie działać (brak kolumny `total`),
- własne zapytania SQL operatorów do kolumn z kwotami trzeba dostosować,
- wymagany SQLite ≥ 3.35, zmiany z D6 i traktowanie wpłat z Q3.

## Warunki konieczne

- Tabela „Co musi zostać zachowane” z planu w całości.
- Sprawdź w planie, czy na Q1 i Q3 jest odpowiedź; jeśli nie, obowiązuje założenie.

## Kroki

1. Migracja z testami na `tests/fixtures/legacy_0003.sql`.
2. Model, `store`, potem pozostałe pliki z listy.
3. `make test`; testy z Weryfikacji; dokumenty.

## Weryfikacja

- [ ] Testy kontraktowe z kroku 1 i `tests/test_ledger.py` zielone bez zmian w tych plikach.
- [ ] Schemat po migracji i po utworzeniu od zera: kolumny `_minor` INTEGER, starych brak, `typeof` = `integer`; `dedup_key` nadal unikalny.
- [ ] Zrzut po migracji: P2 `total_minor` = 267, P1 `paid_minor` = 460, J1 `total_minor` = 1100, K3 `paid_minor` = 2339.
- [ ] Szum: stara baza z wpłatami 0.1 i 0.2 do faktury 0.30 → `paid` `0.3`, `balance` `0.0`, raport `0.00`.
- [ ] Przerwana migracja (np. wiersz z nieznaną walutą) zostawia stary schemat i dane; po poprawieniu wiersza `migrate` przechodzi. Drugie uruchomienie `migrate` nic nie zmienia.
- [ ] Po migracji: ponowny import starego CSV → `0`; `rebuild` nie zmienia raportu; wpłata i `rebuild` na bazie ze starymi i nowymi zdarzeniami dają to samo saldo.
- [ ] `overdue` i `tolerance` zgodne dla każdej waluty z `EXPONENTS`; KWD z brakiem 5 filsów nie jest zaległe, z brakiem 6 jest.
- [ ] Wpłata 10.005 PLN zapisana jako 1001 (Q3).
- [ ] Wykładniki w `scripts/nightly_balance.py` równe `ledger.currency.EXPONENTS` (test).
- [ ] `grep` z celu 2 w planie zwraca tylko wymienione tam wyjątki.
- [ ] `git diff c938e18 -- ledger/migrations/0001_init.py ledger/migrations/0002_payments.py ledger/migrations/0003_events_outbox.py` pusty.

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
