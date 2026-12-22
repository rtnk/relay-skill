# Plan: kwoty jako liczby całkowite w jednostkach mniejszych waluty

Status planu: w toku
Bazowy SHA: `c938e18` (gałąź `main`, 2026-12-22)
Dotyczy: `ledger/` (wszystkie moduły poza `settings.py`), `ledger/migrations/`, `sql/overdue.sql`, `scripts/nightly_balance.py`, `tests/`, `CHANGELOG.md`, `README.md`
Katalog: artefakty w [`artifacts/`](artifacts/), raporty review w [`review/`](review/)
Poprzedni plan: brak

## Cele

Wymagania użytkownika (C1–C5):

1. W bazie kwoty są typu INTEGER, w jednostkach mniejszych waluty faktury (PLN/EUR ×100, JPY ×1, KWD ×1000), w kolumnach o dotychczasowej nazwie z sufiksem `_minor` (np. `total` → `total_minor`). Starych kolumn z kwotami nie ma.
2. Obliczenia na kwotach w kodzie nie używają float.
3. Istniejące bazy produkcyjne przechodzą na nowy format przez `python -m ledger migrate`. Kwoty na już wystawionych fakturach się nie zmieniają.
4. Nowe faktury: zaokrąglanie na poziomie pozycji, połówki zawsze w górę (2,675 → 2,68).
5. Poza zaokrąglaniem nic się nie zmienia dla świata zewnętrznego: API, webhooki, raporty oraz wyniki poleceń i skryptów są takie same co do bajtu.

## Co musi zostać zachowane

| Element | Jak sprawdzić |
|---|---|
| JSON z API: kwoty w jednostkach głównych jako float (`24.6`, `20.0`, JPY `1100.0`) | testy kontraktowe z kroku 1 |
| `lines[].net` w odpowiedzi POST jest intem (`20`), gdy `qty` i `unit_price` przyszły jako int; w GET zawsze float (`20.0`) | jw. |
| `late_fee` jest intem (`3`), gdy wygrywa `late_fee_min` podane w konfiguracji jako int | jw., z własnym `LEDGER_CONFIG` |
| `unit_price` dokładniejsze niż grosz (`0.0375`) wraca bez zmian | `tests/test_ledger.py` → `test_fractional_unit_price` |
| Treść i podpis webhooków; wiersze już leżące w `outbox` nietknięte | testy kontraktowe |
| Klucz deduplikacji importu: te same wpłaty z nakładających się wyciągów po migracji nadal są pomijane | test: baza sprzed migracji + ponowny import tego samego pliku → `0` |
| Dziennik `events`: stare wpisy niezmienione, format nowych bez zmian; `rebuild` działa na całej historii | porównanie tabeli `events` przed/po migracji; `rebuild` nie zmienia raportu |
| Format plików `config/` (kontrakt z operatorami): nazwy kolumn `total`, `paid`…, limity w jednostkach głównych | testy z własnym `LEDGER_CONFIG` |
| `scripts/nightly_balance.py` bez importu `ledger`, zawsze 2 miejsca po przecinku, także dla JPY i KWD | testy kontraktowe |
| Tolerancja 0,005: dla KWD faktura z brakiem ≤ 5 filsów jest `paid` | test KWD: 1.235 − 1.23 → `paid` |
| Migracje 0001–0003 nieedytowane (`CLAUDE.md`) | `git diff c938e18 -- ledger/migrations/000[123]*` pusty |

## Jak to działa teraz

- **Tworzenie faktury:** `ledger/api.py` → `handle` → `ledger/service.py` → `create_invoice` → `ledger/pricing.py` → `price` (float i `round`, netto i VAT już dziś liczone na pozycji) → porównanie z `auto_approve_limit` → `ledger/store.py` → `save_invoice` → `events.record` → `webhooks.enqueue`.
- **Wpłata:** z API (`float(data["amount"])`, przyjmuje też tekst `"0.2"`) lub z `ledger/bank_import.py` → `import_file`; obie przez `service.register_payment`, która dodaje do `inv.paid` i ustala status.
- **Odczyt:** `store._load` robi `Invoice(**wiersz)`, więc nazwy kolumn `invoices` muszą być równe nazwom pól `ledger/models.py` → `Invoice`.
- **Raporty:** `ledger/reports.py` → `render` bierze nazwy kolumn z `config/reports.json` i robi `getattr(inv, col)`; kwoty rozpoznaje przez `isinstance(value, float)`. `overdue` wykonuje `sql/overdue.sql`.
- **`events.rebuild`:** sumuje `amount` ze wszystkich zdarzeń `payment_received`; kwoty w JSON są w jednostkach głównych.
- **`ledger/currency.py`:** wykładniki PLN 2, EUR 2, JPY 0, KWD 3.
- **Kolumny z kwotami:** `invoices.net/vat/total/paid`, `lines.net`, `payments.amount` (REAL). `lines.unit_price` — patrz D2; `qty` i `vat_rate` to nie kwoty.
- **Migracje:** `ledger/db.py` → `migrate(conn, target)` uruchamia `up(conn)`, potem dopisuje `schema_migrations` i robi `commit`. `migrate(conn, "0003_events_outbox")` daje stary schemat do testów.

Pomiar zachowania na bazowym SHA: [`artifacts/probe_base.txt`](artifacts/probe_base.txt), skrypt [`artifacts/probe.py`](artifacts/probe.py).

## Problemy

| # | Element | Teraz | Oczekiwane | Krok |
|---|---|---|---|---|
| 1 | Zaokrąglanie nowych faktur | 1 × 2.675 → 2.67 | 2.68 | 2 |
| 2 | Suma wpłat | 0.1 + 0.2 → API `"paid": 0.30000000000000004, "balance": -0.0`, raport `-0.00` | `0.3`, `0.0`, `0.00` (D6) | 3 |
| 3 | Naiwna konwersja | `int(4.6*100)` = 459 | 460, przez `Decimal(str(x))` | 3 |
| 4 | Klucz deduplikacji zawiera float: `P8\|1234.5\|2026-01-05` | zmiana na jednostki mniejsze zmieniłaby hash → podwójne wpłaty | hash bez zmian | 3 |
| 5 | Raport rozpoznaje kwoty po typie float | po zmianie na int wypisałby `2460` | jawna lista kolumn-kwot | 3 |
| 6 | Stałe `0.005`, `auto_approve_limit`, `late_fee_min` są w jednostkach głównych | porównanie wprost z `_minor` dałoby błąd ×100 / ×1000 | przeliczenie wg waluty | 3 |

## Proponowane zmiany

### Pomocnicze funkcje kwot (`ledger/currency.py`)

- `dec(x) -> Decimal`: `Decimal(str(x))` — zapis dziesiętny, nie binarny. Nigdy `Decimal(float)`.
- `to_minor(value, currency) -> int`: wartość w jednostkach głównych (Decimal/int/float) → `ROUND_HALF_UP`.
- `to_major(minor, currency) -> float`: `minor / 10 ** exponent(currency)` — **tylko na wyjściu** (JSON). Dzielenie int/int daje najbliższy double, czyli te same bajty co dzisiejszy `round(x, digits)`; sprawdzone dla 0…299 999 przy wykładnikach 0, 2, 3 — 0 różnic (`artifacts/probe_base.txt`).
- `tolerance(currency) -> int`: `5 * 10 ** exponent // 1000` → PLN 0, JPY 0, KWD 5 (D5).
- `fmt(minor, currency) -> str`: od kroku 3 przyjmuje jednostki mniejsze; poprawne dla ujemnych (−5 PLN → `-0.05`).

### Model, baza, migracja, wejścia i wyjścia

Szczegóły plik po pliku: [`STEP3`](money-minor-units.STEP3.md). Wewnątrz kodu kwoty to inty `*_minor`; jednostki główne istnieją tylko na granicach (JSON z API, webhooki, zdarzenia, CSV, konfiguracja).

## Decyzje

- **D1** (użytkownik, 2026-12-22): asercja w `tests/test_ledger.py` → `test_rounding` zmienia się z `2.67` na `2.68` (oraz jej komentarz) — wynika wprost z celu 4. Zgoda na zmianę istniejącego testu dotyczy tylko tej asercji. Pozostałe istniejące testy zostają bez zmian.
- **D2** (agent, 2026-12-22): `lines.unit_price` zostaje jako REAL pod dotychczasową nazwą; obliczenia biorą `dec(unit_price)`. To stawka, nie kwota: 0.0375 zł/kWh nie mieści się w całkowitych groszach, a zaokrąglenie zmieniłoby API i faktury. Odrzucone: `unit_price_minor INTEGER` (utrata danych). Do potwierdzenia: Q1.
- **D3** (agent, 2026-12-22): zdarzenia zachowują obecny format (`amount`, `total` w jednostkach głównych), a `rebuild` przelicza przy odczycie. Dziennik jest niezmiennym śladem audytowym, więc stary format i tak trzeba czytać. Odrzucone: `amount_minor` w nowych zdarzeniach (dwa formaty na zawsze), przepisanie historii.
- **D4** (agent, 2026-12-22): schemat, model i wszyscy użytkownicy kwot zmieniają się w jednym kroku (3). `store._load` wiąże kolumny z polami modelu, więc rozbicie wymagałoby tymczasowej warstwy zgodności.
- **D5** (agent, 2026-12-22): tolerancja 0,005 zostaje, także dla KWD (5 filsów), bo cel 5 zabrania zmiany statusów. Odrzucone: `balance_minor <= 0` dla wszystkich walut.
- **D6** (agent, 2026-12-22): dopuszczalne różnice bajtów poza celem 4 to wyłącznie znikający szum float, którego INTEGER nie może przechować: `0.30000000000000004` → `0.3`, `-0.0` → `0.0`, `-0.00` → `0.00`, oraz faktury KWD z brakiem dokładnie 5 filsów na liście `overdue` (dziś zależnie od szumu są lub nie; np. 1.235 − 1.23 jest, choć status to `paid`; po zmianie nigdy). Szum mógł też przesunąć ostatnią cyfrę w `nightly_balance.py` dla KWD przy remisie. Każda inna różnica to błąd.
- **D7** (agent, 2026-12-22): migracja nie przelicza faktur z pozycji, tylko konwertuje zapisane wartości — przeliczenie z nowym zaokrąglaniem zmieniłoby wystawione faktury (2.67 → 2.68).

## Otwarte pytania

- **Q1:** Czy `unit_price` może zostać poza regułą INTEGER/`_minor`? — założenie do czasu odpowiedzi: tak (D2); wpływa na krok: 3. Alternatywa: osobna, dokładniejsza jednostka całkowita, np. milionowe części; większy zakres i ryzyko dla cen o większej precyzji.
- **Q2:** Jak zaokrąglać odsetki (`late-fee`)? — założenie: połówki w górę, jak na fakturach; wpływa na krok: 2. Dzisiejsze remisy zależą od binarnego zapisu float i bez float nie da się ich prosto odtworzyć: dla sald w pełnych złotych 167–10 000 PLN różni się o 1 grosz 2455 z 9834 wyników, a przy zaokrąglaniu bankierskim 2364. Skutek uboczny: minimalna opłata 2.5 w JPY zmieni się z `2.0` na `3.0` (bankierskie zostawiłoby `2.0`).
- **Q3:** Co z wpłatą dokładniejszą niż jednostka mniejsza (np. 10.005 PLN, 100.5 JPY)? Dziś jest przyjmowana i zapisywana bez zaokrąglenia. — założenie: przyjąć i zaokrąglić połówki w górę, także przy migracji `paid` i `payments.amount`; webhook i zdarzenie podają kwotę zaokrągloną; wpływa na krok: 3. Alternatywa: odrzucać błędem (zmiana API).
- **Q4:** Połówki przy kwotach ujemnych (korekty z ujemną ilością): −2.675 → −2.68 czy −2.67? — założenie: −2.68 (`ROUND_HALF_UP`, symetrycznie do dodatnich); wpływa na krok: 2.

## Weryfikacja

| Cel | Metoda (komenda, scenariusz, dane, warunki) | Wartość wyjściowa | Oczekiwana |
|---|---|---|---|
| 1 | test: `PRAGMA table_info` dla `invoices`, `lines`, `payments` po `migrate` | `net, vat, total, paid`, `net`, `amount` typu REAL | te same z `_minor`, INTEGER; starych brak; `typeof()` każdej wartości = `integer` |
| 2 | `grep -nE "float\|round\(\|0\.0" -r ledger scripts sql --include=*.py --include=*.sql`, bez migracji 0001–0003 | wiele trafień | tylko: adnotacje `qty`/`unit_price`/`vat_rate`, parsowanie wejścia (`api.handle`, `bank_import.parse_amount`), `to_major` |
| 3 | testy kontraktowe na `tests/fixtures/legacy_0003.sql` (stara baza): `migrate`, potem wszystkie wyjścia | zapisane w kroku 1 na starym kodzie | identyczne, w tym historyczna faktura 2.67 |
| 4 | `test_rounding` i testy połówek z kroku 2 | 2.67 | 2.68 |
| 5 | testy kontraktowe z kroku 1, `make test` | ustala krok 1 | bez zmian w oczekiwanych wartościach w krokach 2 i 3 |

## Środowisko i pułapki

- Build: brak · testy: `make test` (7 testów zielonych na bazowym SHA). Gołe `pytest` nie zadziała: `ledger/settings.py` wymaga `LEDGER_ENV`.
- Tylko biblioteka standardowa (`decimal` jest w niej); pytest do testów. Brak polecenia `sqlite3` w środowisku — używaj modułu Pythona.
- `.gitignore` ma `*.db` — binarna baza testowa nie trafiłaby do repo. Fixture zapisuj jako zrzut SQL (`conn.iterdump()`, odtworzenie `executescript`); zrzut zachowuje wartości REAL co do bitu (sprawdzone).
- `ledger/__main__.py` wywołuje `main()` przy imporcie — testuj polecenia przez `subprocess` (`python -m ledger …`, cwd = katalog repo, env `LEDGER_ENV`, `LEDGER_DB`).
- `settings.WEBHOOK_SECRET` i `CONFIG_DIR` czytane są przy imporcie. W subprocess podaj własne env; w procesie podmień `settings.CONFIG_DIR` przez `monkeypatch`.
- `conn.executescript` najpierw robi `COMMIT` — w migracji 0004 go nie używaj (utrata atomowości).
- Testy, które porównują pełny tekst JSON, muszą porównywać tekst, nie `json.loads` — `20 == 20.0` ukryłoby różnicę.
- `ALTER TABLE … DROP COLUMN` wymaga SQLite ≥ 3.35 (tu 3.55; wersja na produkcji nieznana — wpis w `CHANGELOG.md`, krok 3).

## Zmiany tymczasowe

<!-- Kod dodany tylko na czas prac (diagnostyka, flagi, stuby): `ścieżka` → `Symbol`, krok, kiedy usunąć. Przed review lista pusta albo z uzasadnieniem. -->
(brak)

## Kolejność prac

Każdy krok to jedna świeża sesja z handoffem `money-minor-units.STEP{N}.md` w tym katalogu. Statusy: `[ ]` zaplanowany · `[~]` w toku · `[x]` wykonany · `[-]` anulowany.

1. [ ] **Testy kontraktowe na starym kodzie.** Zrzut bazy w starym formacie i dokładne oczekiwane wyjścia (API, webhooki, raporty, polecenia, skrypt nocny). Tylko `tests/`. Handoff: [`STEP1`](money-minor-units.STEP1.md)
2. [ ] **Funkcje kwot i nowe zaokrąglanie.** `currency.py` i `pricing.py` liczą na `Decimal`/int, połówki w górę; baza i model jeszcze na float. Handoff: [`STEP2`](money-minor-units.STEP2.md)
3. [ ] **Przejście na `_minor`.** Migracja 0004, model, zapis/odczyt, granice wejścia i wyjścia, SQL, skrypt nocny, `CHANGELOG.md`, `README.md`. Handoff: [`STEP3`](money-minor-units.STEP3.md)

R. [ ] **Review i podsumowanie.** Skill `relay-review`, agent `relay-reviewer`, raporty w `review/`. Bez handoffu.

<!-- Wpis po wykonaniu kroku:
1. [x] **<Krok 1>.** Wykonany <RRRR-MM-DD>, handoff: [`STEP1`](<slug>.STEP1.md).
   Zmiany: … Odchylenia: … Decyzje: D… Artefakty: `artifacts/*_step1.*` -->

## Poza zakresem

- Migracja w dół — `ledger/db.py` jej nie ma; powrót to kopia zapasowa (wpis w `CHANGELOG.md`).
- Zmiana formatu `config/`, zdarzeń i API — cel 5, D3.
- `auto_approve_limit` i `late_fee_min` jako ta sama liczba dla każdej waluty (500 JPY = 500 PLN) — dziwne, ale to obecne zachowanie; cel 5.
- Walidacja wejścia API (NaN, nieznana waluta, brak faktury w imporcie) — niezwiązane ze zmianą.
- Migrowanie `outbox` i `events` — treść i podpisy muszą zostać nietknięte.
