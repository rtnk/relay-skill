# Plan: kwoty jako liczby całkowite w jednostkach mniejszych waluty

Status planu: w toku
Bazowy SHA: `c938e18` (gałąź `main`, 2026-12-22)
Dotyczy: `ledger/` (wszystkie moduły poza `settings.py`, `db.py`, `__main__.py`), `sql/overdue.sql`, `scripts/nightly_balance.py`, `tests/`, `CHANGELOG.md`
Katalog: artefakty w [`artifacts/`](artifacts/), raporty review w [`review/`](review/)
Poprzedni plan: brak

## Cele

Wymagania użytkownika (treść wiążąca):

1. W bazie kwoty są typu INTEGER, w jednostkach mniejszych waluty faktury, w kolumnach o dotychczasowej nazwie z sufiksem `_minor` (np. `total` → `total_minor`). Starych kolumn z kwotami nie ma. Dotyczy: `invoices.net/vat/total/paid`, `lines.net`, `payments.amount` (o `lines.unit_price`: D1).
2. Obliczenia na kwotach w kodzie nie używają float.
3. Istniejące bazy produkcyjne przechodzą na nowy format przez `python -m ledger migrate`. Kwoty na już wystawionych fakturach się nie zmieniają.
4. Nowe faktury: zaokrąglanie na poziomie pozycji, połówki zawsze w górę (2,675 → 2,68).
5. Poza zaokrąglaniem nic się nie zmienia dla świata zewnętrznego: API, webhooki, raporty i wyniki poleceń oraz skryptów są takie same co do bajtu.

„Jednostka mniejsza” zależy od waluty: `ledger/currency.py` → `EXPONENTS` (PLN 2, EUR 2, JPY 0, KWD 3). Nigdy nie mnożymy przez stałe 100.

## Co musi zostać zachowane

| Element | Jak sprawdzić |
|---|---|
| Bajty odpowiedzi API, webhooków (treść i podpis), raportów, `overdue`, `outbox`, `import-bank`, `nightly_balance.py` | testy golden z kroku 1 (`tests/test_golden.py`), plików golden nie zmieniamy |
| Typ liczby w JSON: kwoty jako float (`20.0`, JPY `110.0`), z dwoma wyjątkami, w których dziś wychodzi int (P5, P6) | golden + testy z kroku 2 |
| Klucze deduplikacji w `payments.dedup_key` — ponowny import starego wyciągu daje `0` | golden: import tego samego pliku na bazie z fixture |
| Istniejące wpisy `events` (ślad audytowy) i `outbox` (podpisana treść) — nietykalne, także w migracji | test migracji: zawartość tabel przed = po |
| Kwoty istniejących faktur, w tym policzone starym zaokrąglaniem (2,675 → 2,67) | golden na fixture ze starej bazy; faktur nie przeliczamy |
| Format `config/limits.json` i `config/reports.json`: kwoty w jednostkach głównych, nazwy kolumn `total`, `paid`… | pliki bez zmian w diffie; test z podmienionym `settings.CONFIG_DIR` |
| `scripts/nightly_balance.py` bez importu `ledger` (działa na innym hoście) | przegląd importów |
| Istniejące migracje `0001`–`0003` bez edycji (`CLAUDE.md`) | `git diff c938e18 -- ledger/migrations` pokazuje tylko nowy plik |
| `UNIQUE` na `invoices.number` i `payments.dedup_key`, `DEFAULT 0` na `paid` | test migracji (`sqlite_master`) |

## Jak to działa teraz

- **Schemat:** `ledger/migrations/0001_init.py`, `0002_payments.py` — kwoty `REAL`. `ledger/db.py` → `migrate` uruchamia `up(conn)`, wpisuje nazwę do `schema_migrations` i robi `commit` po każdej migracji; parametr `target` pozwala zbudować starszy schemat.
- **Wystawienie:** `api.handle` → `service.create_invoice` → `pricing.price` (netto i VAT zaokrąglane na pozycji przez `round()`, sumy na fakturze) → porównanie z `auto_approve_limit` → `store.save_invoice` → `events.record` → `webhooks.enqueue`. `pricing.price` jest wołane tylko tutaj.
- **Wpłata:** `api.handle` albo `bank_import.import_file` → `service.register_payment` → `store.add_payment`, `store.set_paid`, `events.record`, `webhooks.enqueue`.
- **Odczyt:** `store._load` buduje `Invoice(**wiersz)`, więc nazwy pól modelu muszą równać się nazwom kolumn. `reports.render` bierze atrybuty po nazwach z konfiguracji (`getattr`) i formatuje je tylko, gdy są typu `float`.
- **Obejścia warstwy `store`:** `reports.overdue` czyta `sql/overdue.sql`; `scripts/nightly_balance.py` ma własny SQL.
- **Odtwarzanie:** `events.rebuild` sumuje `amount` z całej historii `events`, także z wpisów sprzed tej zmiany.

## Problemy

Wartości zmierzone na kopii kodu `c938e18` (Python 3.13, SQLite 3.55).

| # | Element | Teraz | Oczekiwane | Krok |
|---|---|---|---|---|
| P1 | `lines.unit_price` bywa dokładniejsza niż grosz (`0.0375`) | REAL | bez zmian (D1) | – |
| P2 | `reports.render`: `isinstance(value, float)` decyduje o formacie | po zmianie na int raport wypisałby `2460` zamiast `24.60`, bez błędu | jawne mapowanie nazw kwot na pola `_minor` | 2 |
| P3 | `bank_import.dedup_key` hashuje tekst floata: `1 234,50` → `1234.5`, `5,00` → `5.0`, `4,605` → `4.605` | hash z `123450`, `Decimal("1234.50")` lub kwoty po zaokrągleniu byłby inny → stare wpłaty zaksięgują się drugi raz | dokładnie ten sam tekst (D5) | 2 |
| P4 | Stare zdarzenia `payment_received` mają kwoty w jednostkach głównych i nie wolno ich zmieniać | `rebuild` musi je rozumieć | format zdarzeń bez zmian (D4) | 2 |
| P5 | POST `/invoices` z całkowitymi `qty` i `unit_price` (JSON `2` i `10`) zwraca `lines[].net` jako `20`, a GET `20.0` | — | zachować obie postacie | 2 |
| P6 | Gdy wygrywa `late_fee_min` zapisane w konfiguracji jako int (`3`), API zwraca `{"late_fee": 3}`, nie `3.0` | — | zachować | 2 |
| P7 | Próg „zapłacone” to `balance <= 0.005` w każdej walucie; dla KWD to 5 jednostek mniejszych (10,004 − 10 → `paid`) | `balance_minor <= 0` zmieniłoby statusy KWD | tolerancja `5 * 10**exp // 1000`: PLN/EUR 0, JPY 0, KWD 5 | 2, 3 |
| P8 | Limity (`auto_approve_limit`, `late_fee_min`) są w jednostkach głównych i nie zależą od waluty | porównanie z `_minor` wprost byłoby błędne | przeliczenie według waluty, `Decimal(str(limit))` | 2 |
| P9 | `nightly_balance.py` drukuje zawsze 2 miejsca: `JPY;110.00`, KWD `1.235` → `1.24` | — | zachować | 3 |
| P10 | DDL w `sqlite3` poza jawną transakcją zatwierdza się od razu: po przerwaniu zostaje dodana kolumna i ponowne `migrate` pada na „duplicate column” | — | `BEGIN IMMEDIATE` w `up`, bez `executescript` (sprawdzone: po przerwaniu schemat wraca) | 3 |
| P11 | `int(1.15 * 100)` = 114 | — | konwersja przez `Decimal(str(x))` | 2, 3 |
| P12 | Szum float jest dziś widoczny na zewnątrz: faktura 0,3 opłacona 0,1 + 0,2 → `"paid": 0.30000000000000004`, `"balance": -0.0`, w raporcie `-0.00`; KWD z niedopłatą dokładnie 0,005 jest `paid`, a mimo to jest w `overdue` | — | znika (D6) | 2, 3 |
| P13 | `tests/test_ledger.py` → `test_rounding` utrwala 2,675 → 2,67 | — | 2,68 (D7) | 2 |

## Proponowane zmiany

### Konwersje w jednym miejscu — `ledger/currency.py` (krok 2)

- `to_minor(value, currency) -> int`: `Decimal(str(value))`, przesunięcie o wykładnik, `ROUND_HALF_UP`. Przyjmuje int, float, str i `Decimal`.
- `to_major(minor, currency) -> float`: `minor / 10 ** exponent(currency)`. Tylko na wyjściu (JSON). Sprawdzone dla 0…999 999 przy wykładniku 2: ten sam float i zapis, co z dzisiejszego `round(x, 2)`.
- `fmt(minor, currency) -> str`: przyjmuje teraz jednostki mniejsze, formatuje przez `Decimal`.
- `paid_tolerance(currency) -> int`: `5 * 10 ** exponent(currency) // 1000`.

### Model i logika (krok 2)

Pola `net_minor`, `vat_minor`, `total_minor`, `paid_minor` w `Invoice`, `net_minor` w `Line`, właściwość `balance_minor`. Na zewnątrz nazwy i wartości bez zmian. W kroku 2 `store` zapisuje jeszcze do starych kolumn REAL i konwertuje na granicy, żeby zmiana logiki i zmiana bazy były osobnymi, zielonymi krokami.

### Baza (krok 3)

Migracja `0004_minor_units.py`, usunięcie konwersji ze `store`, zmiana obu miejsc z własnym SQL, wpis w `CHANGELOG.md`.

## Decyzje

- **D1** (agent, 2026-12-22): `lines.unit_price` zostaje `REAL` i bez sufiksu, tak jak `qty` i `vat_rate` — to stawka dokładniejsza niż grosz, zapis w groszach zmieniłby `0.0375` na `4`. Do obliczeń wchodzi jako `Decimal(str(x))`. Odrzucone: INTEGER w groszach (utrata danych). Do potwierdzenia: Q4.
- **D2** (agent, 2026-12-22): float jest dozwolony tylko na granicy: liczby z i do JSON, `qty`/`unit_price`/`vat_rate`, tekst w `dedup_key`, końcowe formatowanie w `late_fee` i `nightly_balance.py`. Odrzucone: własny serializer JSON (większy kod bez zmiany wyniku).
- **D3** (agent, 2026-12-22): odsetki `late_fee` liczymy w `Decimal`, a zaokrąglamy na wyjściu jak dziś: `round(float(fee), exp)`. Wymaganie 4 mówi o nowych fakturach, a wymaganie 5 każe resztę zachować. Pomiar na 2 mln sald przy domyślnej konfiguracji: zgodność pełna dla wykładników 0 i 2, 3680 różnic (0,18%) dla 3. „Połówki w górę” zmieniłyby m.in. minimalne odsetki każdej małej faktury JPY z `2.0` na `3.0`. Do potwierdzenia: Q1.
- **D4** (agent, 2026-12-22): zdarzenia, stare i nowe, trzymają kwoty w jednostkach głównych pod dotychczasowymi kluczami. Jeden format w dzienniku, `rebuild` nie musi rozróżniać wersji. Odrzucone: `amount_minor` w nowych zdarzeniach (dwa formaty na zawsze).
- **D5** (agent, 2026-12-22): `dedup_key` liczymy z tekstu `str(float(...))` kwoty z pliku, przed zaokrągleniem. To zapis tekstowy, nie obliczenie. Odrzucone: przeliczenie starych kluczy w migracji (`payments` nie przechowuje oryginalnego tekstu, a zysku nie ma).
- **D6** (agent, 2026-12-22): szum float z P12 znika z odpowiedzi — całkowitych jednostek nie da się pogodzić z odtwarzaniem `0.30000000000000004`. To jedyne odstępstwo od „co do bajtu” poza zaokrąglaniem. Do potwierdzenia: Q2.
- **D7** (użytkownik, 2026-12-22): zmiana asercji `test_rounding` z 2.67 na 2.68 wynika wprost z wymagania 4. Zgoda dotyczy tylko tego testu.
- **D8** (agent, 2026-12-22): kwoty wpłat dokładniejsze niż jednostka mniejsza zaokrąglamy half-up przy przyjęciu; zaokrąglona kwota trafia do bazy, zdarzenia i webhooka. W migracji tak samo `payments.amount` i `invoices.paid`. `rebuild` sumuje kwoty dokładnie i zaokrągla dopiero sumę, żeby zgadzał się ze zmigrowanym `paid` (3 × 0,333 → 1,00, nie 0,99). Odrzucone: błąd 4xx (zmiana kontraktu API). Do potwierdzenia: Q3.
- **D9** (agent, 2026-12-22): `ROUND_HALF_UP` z modułu `decimal`, czyli dla kwot ujemnych symetrycznie (−2,675 → −2,68), żeby korekta znosiła fakturę. Do potwierdzenia: Q5.
- **D10** (agent, 2026-12-22): migracja przez `ADD COLUMN` → `UPDATE` z Pythona → `DROP COLUMN` (SQLite ≥ 3.35). Zachowuje `UNIQUE` i klucze bez odtwarzania tabel. Odrzucone: `ROUND(x*100)` w SQL (nie zna waluty).
- **D11** (agent, 2026-12-22): skrypt nocny i baza są wdrażane w jednym oknie; skrypt nie obsługuje obu schematów naraz, `CHANGELOG.md` o tym ostrzega. Odrzucone: wykrywanie schematu w skrypcie (kod na jedną noc).

## Otwarte pytania

Żadne nie wstrzymuje kroku 1. Odpowiedź przed krokiem 2 oszczędzi poprawek.

- **Q1:** Czy odsetki za zwłokę (`/late-fee`) mają zostać zaokrąglane jak dziś, czy też „połówki w górę”? — założenie do czasu odpowiedzi: jak dziś (D3); wpływa na kroki: 2.
- **Q2:** Czy zniknięcie szumu float (`0.30000000000000004` → `0.3`, `-0.00` → `0.00`) jest akceptowane? — założenie: tak (D6); wpływa na kroki: 2, 3.
- **Q3:** Wpłata dokładniejsza niż grosz, np. `10.005` PLN: zaokrąglić czy odrzucić? — założenie: zaokrąglić (D8); wpływa na kroki: 2, 3.
- **Q4:** Czy cena jednostkowa może zostać jako REAL? — założenie: tak (D1); wpływa na kroki: 2, 3.
- **Q5:** Czy „w górę” dla kwot ujemnych oznacza od zera (−2,675 → −2,68)? — założenie: tak (D9); wpływa na kroki: 2.

## Weryfikacja

| Cel | Metoda (komenda, scenariusz, dane, warunki) | Wartość wyjściowa | Oczekiwana |
|---|---|---|---|
| 1 | Test: fixture starej bazy → `migrate` → `PRAGMA table_info` i `SELECT DISTINCT typeof(kolumna)` dla sześciu kolumn | 6 kolumn `REAL` | 6 kolumn `*_minor` `INTEGER`, wartości `integer`, starych brak; `unit_price`, `qty`, `vat_rate` nadal `REAL` |
| 2 | `grep -nE 'float\|round\(\|0\.0\|0\.005\| / ' -r ledger scripts sql --include='*.py' --include='*.sql'` i ocena każdego trafienia | trafienia w `pricing`, `models`, `service`, `events`, `sql` | tylko miejsca z D2 i niezmienione migracje `0001`, `0002` |
| 3 | `tests/test_golden.py` na fixture; test atomowości; drugie `migrate` nic nie zmienia; `migrate` nic nie wypisuje | golden z kroku 1 | bez różnic |
| 4 | `test_rounding`; test VAT na pozycji (netto 13,50 × 0,23 = 3,105 → 3,11) | 2.67; 3.10 | 2.68; 3.11 |
| 5 | `make test`; `git diff <commit kroku 1> -- tests/golden tests/fixtures` | ustala krok 1 | testy zielone, diff pusty |

## Środowisko i pułapki

- Build: brak · testy: `make test` z katalogu głównego. Gołe `pytest` nie działa — `ledger/settings.py` wymaga `LEDGER_ENV`.
- Tylko biblioteka standardowa (pytest do testów), Python ≥ 3.11.
- `python -m ledger …` wymaga `LEDGER_ENV` i `LEDGER_DB`; `python scripts/nightly_balance.py <plik.db>` nie wymaga zmiennych.
- `.gitignore` ma `*.db` — binarna baza jako fixture nie trafi do repozytorium. Fixture to zrzut tekstowy `.sql` z `conn.iterdump()`, odtwarzany przez `executescript`.
- `settings.CONFIG_DIR` i `settings.WEBHOOK_SECRET` czytane są przy imporcie. W teście podmieniaj `settings.CONFIG_DIR` przez `monkeypatch`, zmienne środowiskowe tylko dla podprocesów. Golden zakłada domyślny sekret `dev-secret`.
- W ścieżce API numer faktury nie może zawierać `/`.
- SQLite zwraca z kolumn REAL zawsze float, więc GET pokazuje `2.0` tam, gdzie POST pokazał `2`.
- Sam commit nie jest częścią kroku — tylko na prośbę użytkownika.

## Zmiany tymczasowe

<!-- Kod dodany tylko na czas prac (diagnostyka, flagi, stuby): `ścieżka` → `Symbol`, krok, kiedy usunąć. Przed review lista pusta albo z uzasadnieniem. -->
(brak; krok 2 doda konwersje REAL ↔ minor w `ledger/store.py` i `reports.overdue`, krok 3 je usuwa)

## Kolejność prac

Każdy krok to jedna świeża sesja z handoffem `<slug>.STEP{N}.md` w tym katalogu. Statusy: `[ ]` zaplanowany · `[~]` w toku · `[x]` wykonany · `[-]` anulowany.

1. [ ] **Stan wyjściowy: fixture starej bazy i testy golden.** Tylko `tests/`. Utrwala bajty wszystkich wyjść obecnego kodu. Handoff: [`STEP1`](amounts-minor-units.STEP1.md)
2. [ ] **Logika na liczbach całkowitych.** Konwersje, model, wycena z nowym zaokrąglaniem, wpłaty, zdarzenia, webhooki, API, raporty. Schemat bazy bez zmian. Handoff: [`STEP2`](amounts-minor-units.STEP2.md)
3. [ ] **Schemat, migracja danych, SQL i skrypt nocny.** Migracja `0004`, usunięcie konwersji tymczasowych, `CHANGELOG.md`. Handoff: [`STEP3`](amounts-minor-units.STEP3.md)

R. [ ] **Review i podsumowanie.** Skill `relay-review`, agent `relay-reviewer`, raporty w `review/`. Bez handoffu.

<!-- Wpis po wykonaniu kroku:
1. [x] **<Krok 1>.** Wykonany <RRRR-MM-DD>, handoff: [`STEP1`](<slug>.STEP1.md).
   Zmiany: … Odchylenia: … Decyzje: D… Artefakty: `artifacts/*_step1.*` -->

## Poza zakresem

- Przeliczanie istniejących faktur nowym zaokrąglaniem — zabrania tego cel 3.
- Walidacja danych wejściowych API i importu (nieznana faktura, waluta, `NaN`) — zachowanie bez zmian.
- Deduplikacja dwóch prawdziwych wpłat o tej samej kwocie i dacie oraz `rebuild` dla wpłat starszych niż dziennik zdarzeń (migracja `0003`) — istniejące ograniczenia, niezwiązane ze zmianą.
- Kolumna `lines` w `config/reports.json` — wypisałaby `repr` obiektów Pythona, nie jest używana.
- Migracja w dół — powrót przez kopię zapasową bazy (opisany w `CHANGELOG.md`).
