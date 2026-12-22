# Plan: kwoty jako liczby całkowite w jednostkach mniejszych waluty

Status planu: w toku
Bazowy SHA: `c938e18` (gałąź `main`, 2026-12-22)
Dotyczy: całe `ledger/`, nowa migracja `0004`, `sql/overdue.sql`, `scripts/nightly_balance.py`, `tests/`
Katalog: artefakty w [`artifacts/`](artifacts/), raporty review w [`review/`](review/)
Poprzedni plan: brak

## Cele

1. W bazie kwoty są typu INTEGER, w jednostkach mniejszych waluty faktury (PLN/EUR ×100, JPY ×1, KWD ×1000), w kolumnach o dotychczasowej nazwie z sufiksem `_minor`: `invoices.net_minor`, `vat_minor`, `total_minor`, `paid_minor`; `lines.net_minor`; `payments.amount_minor`. Starych kolumn z kwotami nie ma. (`lines.unit_price` to stawka, nie kwota — D1.)
2. Obliczenia na kwotach w kodzie nie używają float (granica: D2).
3. Istniejące bazy produkcyjne przechodzą na nowy format przez `python -m ledger migrate`. Kwoty na już wystawionych fakturach się nie zmieniają — migracja przelicza zapisane wartości, nigdy nie wycenia faktur od nowa.
4. Nowe faktury: zaokrąglanie na poziomie pozycji, połówki zawsze w górę (2,675 → 2,68).
5. Poza zaokrąglaniem nic się nie zmienia dla świata zewnętrznego: API, webhooki, raporty i wyniki poleceń oraz skryptów są takie same co do bajtu (nieuniknione wyjątki: „Akceptowane różnice”).

## Co musi zostać zachowane

| Element | Jak sprawdzić |
|---|---|
| Odpowiedzi API: liczby JSON w jednostkach głównych, zawsze z kropką (`20.0`, JPY `330.0`), kolejność kluczy | testy złote z kroku 1 |
| `lines[].net` w odpowiedzi POST /invoices to `20` (nie `20.0`), gdy `qty` i `unit_price` przyszły jako int; `qty`/`unit_price` oddawane w typie z wejścia. GET oddaje `20.0`, `2.0`, `10.0` | test złoty; `artifacts/baseline_probe.txt`, sekcje INT |
| `late_fee` jako int (`3`), gdy wygrywa `late_fee_min` podane przez operatora jako int | test złoty z własnym `LEDGER_CONFIG` |
| Webhooki: treść i podpis; niewysłane wpisy `outbox` sprzed migracji nietknięte | testy złote, porównanie tabeli przed/po |
| `events`: stare wpisy nietknięte (ślad audytowy), `rebuild` działa na historii sprzed i po migracji | testy złote + test mieszanej historii |
| `payments.dedup_key`: SHA1 z tekstu kwoty w dotychczasowej postaci (`4.6`, `1000.5`, `30.0`) — bank przysyła nakładające się wyciągi, także już zaimportowane przed migracją | import tego samego wyciągu przed i po migracji → `0` |
| `config/limits.json`, `config/reports.json`: format i nazwy kolumn (`total`, `net`…), kwoty limitów w jednostkach głównych; operatorzy mają własne wersje, także z intami | testy z własnym `LEDGER_CONFIG` |
| Tolerancja 0,005 jednostki głównej: KWD z brakiem do 5 filsów jest `paid` i nie jest zaległa | test KWD z brakiem 0,003 |
| `nightly_balance.py`: zawsze 2 miejsca (`JPY;300.00`, `KWD;1.24`), bez importu `ledger` | test złoty |
| Migracje 0001–0003 bez zmian | `git diff c938e18 -- ledger/migrations/000[123]*` pusty |
| Tylko biblioteka standardowa, Python ≥ 3.11 | przegląd importów |

### Akceptowane różnice

Konsekwencja całkowitych jednostek i zaokrąglania; nie wchodzą do testów złotych „co do bajtu”:

- Nowe faktury z połówkami (Cel 4) i `late_fee` wypadające na połówce (Q2).
- Szum float w `paid`/`balance`: po wpłatach 0.1 + 0.2 dziś `"paid": 0.30000000000000004`, `"balance": -0.0`, raport `-0.00`; po zmianie `0.3`, `0.0`, `0.00`.
- Wpłaty z ułamkiem jednostki mniejszej (np. 10.005 PLN) są zaokrąglane (Q3).
- KWD z brakiem równo 0,005: dziś obecność w `overdue` zależy od szumu float (sonda: 1.235−1.23 i 10.005−10 trafiają na listę, choć status to `paid`). Po zmianie nigdy nie trafiają, zgodnie z warunkiem `> 0.005`.
- Pozycja z ujemną ilością i ceną `0.0`: `-0.0` → `0.0`.

## Jak to działa teraz

Stan na bazowym SHA; zmierzone zachowanie: [`artifacts/baseline_probe.txt`](artifacts/baseline_probe.txt).

- `ledger/pricing.py` → `price`: `round()` na float dla netto i VAT **każdej pozycji**, potem suma. `late_fee`: `max(saldo * procent / 100, minimum)`, potem `round`.
- `ledger/models.py` → `Line`, `Invoice`: float; `Invoice.balance` = `round(total - paid, 3)`.
- `ledger/service.py` → `create_invoice` porównuje `total` z `auto_approve_limit` bez względu na walutę (500 JPY, 500 KWD); `register_payment` dolicza wpłatę, status `paid` przy `balance <= 0.005`. Obie zapisują `events` i `outbox`.
- `ledger/store.py`: SQL; `_load` robi `Invoice(**wiersz)`, więc **nazwy kolumn muszą równać się nazwom pól modelu**.
- `ledger/api.py` → `_view` wstawia pola modelu wprost do JSON; `handle` robi `float(data["amount"])` (przyjmuje też tekst `"10.005"` i int).
- `ledger/bank_import.py`: `parse_amount` → float; `dedup_key` haszuje `f"{number}|{amount}|{paid_on}"`, czyli `repr` floata.
- `ledger/events.py` → `rebuild`: sumuje `amount` z JSON; status zmienia tylko fakturom z niezerowym `paid`.
- `ledger/reports.py` → `render`: kolumny z konfiguracji przez `getattr(inv, col)`, a **o formatowaniu decyduje `isinstance(value, float)`** — int wypisałby się jako surowe grosze. `overdue` używa `sql/overdue.sql`.
- `scripts/nightly_balance.py`: własny SQL na `total - paid`, działa na innym hoście.
- `ledger/db.py` → `migrate(conn, target=None)`: uruchamia wszystkie moduły z `ledger/migrations/` po nazwie i commituje po każdym. `target` pozwala zbudować stary schemat w teście: `db.migrate(c, "0003_events_outbox")`.

## Problemy

| # | Element | Teraz | Oczekiwane | Krok |
|---|---|---|---|---|
| 1 | Brak testów na bajty wyjścia; po zmianie schematu stary kod nie wytworzy danych wzorcowych | 7 testów | testy złote i zrzut starej bazy | 1 |
| 2 | Połówki | 2.675 → 2.67 | 2.68 | 2 |
| 3 | Obliczenia na float | wszędzie | int / `Decimal` | 2 |
| 4 | Schemat REAL, `sql/`, skrypt nocny | `total` … | `total_minor` … | 3 |
| 5 | `reports.render` poznaje kwotę po typie float | — | jawna mapa nazw kwot | 2 |
| 6 | DDL w `sqlite3` nie otwiera transakcji, a `executescript` commituje: przerwana migracja zostawiłaby bazę w połowie | — | jawne `BEGIN IMMEDIATE`, rollback przy błędzie | 3 |

## Proponowane zmiany

### Jednostki — `ledger/currency.py` (krok 2)

- `dec(x)`: int → `Decimal(x)`, float → `Decimal(repr(x))`, Decimal bez zmian, inny typ → `TypeError`. Tak liczba 2.675 z JSON jest dokładnie 2,675. `TypeError` dla tekstu jest celowy: dziś `qty: "2"` z ceną float też kończy się błędem.
- `to_minor(x, currency)`: `dec(x)` × 10^wykładnik, `ROUND_HALF_UP`, wynik int.
- `to_number(minor, currency)`: `minor / 10**exponent` → float do JSON. Dzielenie int/int jest poprawnie zaokrąglane, więc `repr` równa się dzisiejszemu `round(x, digits)` (sprawdzone na 300 tys. losowych wartości, 0 różnic).
- `fmt(minor, currency)`: przyjmuje jednostki mniejsze, wynik tekstowy jak dziś.
- `tolerance(currency)`: `5 * 10**exponent // 1000` → PLN/EUR 0, JPY 0, KWD 5.

### Kod w pamięci (krok 2)

Pola modelu dostają sufiks `_minor` (`Line.net_minor`, `Invoice.net_minor/vat_minor/total_minor/paid_minor`, `balance_minor`). Nazwy zewnętrzne (JSON, kolumny raportów) zostają i są tłumaczone na granicy. Do kroku 3 `store` konwertuje w obie strony, bo baza jest jeszcze REAL.

### Baza (krok 3)

Migracja `0004_amounts_minor.py`, przełączenie `store`, `sql/overdue.sql`, skryptu nocnego, wpis w `CHANGELOG.md`.

## Decyzje

- **D1** (agent, 2026-12-22): `lines.unit_price` zostaje `REAL` pod starą nazwą — to stawka, bywa dokładniejsza niż grosz (`0.0375`, zob. `ledger/models.py` i `test_fractional_unit_price`), więc nie zmieści się w INTEGER bez utraty danych. Podobnie `qty` i `vat_rate`. W obliczeniach przechodzą przez `dec()`. Odrzucone: `unit_price_minor` INTEGER (gubi dane), TEXT (zmiana bez korzyści).
- **D2** (agent, 2026-12-22): float wolno użyć wyłącznie na wyjściu: `to_number` do JSON i formatowanie w `nightly_balance.py`; na wejściu wartości z `json.loads`/REAL od razu przechodzą przez `dec()`. Powód: `json` nie serializuje `Decimal`, a bajty mają zostać te same. Odrzucone: własny serializer JSON.
- **D3** (agent, 2026-12-22): format `events` się nie zmienia — nowe wpisy nadal mają `amount`/`total` w jednostkach głównych. `rebuild` ma wtedy jeden format, a starych wpisów i tak nie wolno ruszać. Odrzucone: `amount_minor` w nowych wpisach (dwa formaty na zawsze).
- **D4** (agent, 2026-12-22): `dedup_key` liczony z dotychczasowego tekstu kwoty; kluczy w bazie nie przeliczamy. Odrzucone: klucz z jednostek mniejszych (ponowny import starych wyciągów zdublowałby wpłaty).
- **D5** (użytkownik, 2026-12-22): zaokrąglanie 2,675 → 2,68 jest wymaganiem, więc **zmiana asercji `test_rounding` z `2.67` na `2.68` (i komentarza) jest zatwierdzona** — bez ponownego pytania. Innych istniejących asercji nie zmieniamy.
- **D6** (agent, 2026-12-22): netto i VAT zaokrąglane na każdej pozycji, faktura to suma pozycji — jak dziś, tylko połówki w górę. Odrzucone: VAT od sumy (zmienia kwoty ponad wymaganie).
- **D7** (agent, 2026-12-22): migracja przebudowuje tabele (nowa tabela → kopia → `DROP` → `RENAME`), bo `ALTER TABLE … DROP COLUMN` wymaga SQLite ≥ 3.35, a wersja na produkcji jest nieznana. Zachowuje `id`, `UNIQUE`, `REFERENCES`, `DEFAULT`.
- **D8** (agent, 2026-12-22): kwoty wystawionych faktur (`net`, `vat`, `total`, `lines.net`) muszą przejść dokładnie; wartość niereprezentowalna w jednostkach mniejszych albo nieznana waluta przerywa migrację z numerem faktury i bez zmian w bazie. Obecny kod zawsze je zaokrąglał, więc to oznacza ręczną ingerencję. `paid` i `payments.amount` są zaokrąglane (szum float, Q3).
- **D9** (agent, 2026-12-22): migracja ma własną kopię wykładników walut i nie importuje kodu `ledger`, żeby późniejsze zmiany kodu nie zmieniły jej działania.

## Otwarte pytania

- **Q1:** „W górę” dla kwot ujemnych (korekty, rabaty: −2,675)? — założenie: `ROUND_HALF_UP`, czyli od zera, −2,68, symetrycznie do faktury dodatniej. Alternatywa: ku +∞, −2,67. Wpływa na krok 2.
- **Q2:** Czy połówki w górę dotyczą też `late_fee` (1,5% od 167,00 = 2,505: dziś 2.5)? — założenie: tak, 2.51. Dzisiejszy wynik na połówkach zależy od reprezentacji binarnej, więc bez float nie da się go odtworzyć. Wpływa na krok 2.
- **Q3:** Wpłaty z ułamkiem jednostki mniejszej (10.005 PLN, 100.5 JPY)? — założenie: przyjmujemy i zaokrąglamy połówki w górę, w API, imporcie i migracji; webhook i odpowiedź pokazują kwotę zaokrągloną. Alternatywa: odrzucać (nowy błąd w API). Wpływa na kroki 2 i 3.

## Weryfikacja

| Cel | Metoda (komenda, scenariusz, dane, warunki) | Wartość wyjściowa | Oczekiwana |
|---|---|---|---|
| 1 | Test: po `migrate` `PRAGMA table_info` każdej tabeli i `typeof()` każdej kwoty, na bazie nowej i zmigrowanej | kolumny REAL | tylko `*_minor` INTEGER, `typeof` = `integer` |
| 2 | `grep -nE 'float\|round\(\|/ ?10' -r ledger scripts sql` i przegląd trafień | wiele | tylko miejsca z D1/D2 |
| 3 | Zrzut starej bazy → `python3 -m ledger migrate` → porównanie każdej kwoty ze starą; test przerwania (D8) | — | równe; przy błędzie baza bez zmian |
| 4 | `test_rounding` + testy: 2.675 → 2.68, 1.005 → 1.01, VAT 10.5 × 0.23 → 2.42, KWD, JPY | 2.67 | 2.68 itd. |
| 5 | Testy złote z kroku 1, plików wzorcowych nie zmieniamy | ustala krok 1 | bez różnic |

## Środowisko i pułapki

- Build: brak · testy: `make test` (gołe `pytest` nie działa — wymagane `LEDGER_ENV`). Stan wyjściowy: 7 testów przechodzi (Python 3.13.18, SQLite 3.55.0).
- CLI: `LEDGER_ENV=test LEDGER_DB=/tmp/x.db python3 -m ledger <polecenie>`. Ustaw też/wyczyść `LEDGER_CONFIG` i `LEDGER_WEBHOOK_SECRET` (podpis zależy od sekretu, domyślnie `dev-secret`).
- `ledger/__main__.py` wykonuje się przy imporcie — testuj CLI przez `subprocess`.
- `*.db` jest w `.gitignore` — bazy wzorcowe trzymaj jako zrzut SQL (`conn.iterdump()`), wczytywany przez `executescript`.
- Każdy plik w `ledger/migrations/` uruchamia się automatycznie — nie zostawiaj tam niegotowej migracji.
- `artifacts/baseline_probe.py` działa tylko na kodzie sprzed kroku 2; potem uruchamiaj w worktree: `git worktree add /tmp/old c938e18` (po użyciu `git worktree remove /tmp/old`).
- Konwencje repozytorium: `CLAUDE.md`.

## Zmiany tymczasowe

<!-- Kod dodany tylko na czas prac (diagnostyka, flagi, stuby): `ścieżka` → `Symbol`, krok, kiedy usunąć. Przed review lista pusta albo z uzasadnieniem. -->
(brak; krok 2 doda konwersję REAL ↔ jednostki mniejsze w `store` i `reports.overdue`, krok 3 ją usuwa)

## Kolejność prac

Każdy krok to jedna świeża sesja z handoffem `<slug>.STEP{N}.md` w tym katalogu. Statusy: `[ ]` zaplanowany · `[~]` w toku · `[x]` wykonany · `[-]` anulowany.

1. [ ] **Testy złote i zrzut starej bazy.** Utrwalenie dzisiejszych bajtów wyjścia i danych sprzed migracji; tylko `tests/`. Handoff: [`STEP1`](amounts-minor-units.STEP1.md)
2. [ ] **Obliczenia na liczbach całkowitych.** `currency`, modele, wycena, wpłaty, raporty, import, `rebuild`; połówki w górę. Schemat bazy bez zmian. Handoff: [`STEP2`](amounts-minor-units.STEP2.md)
3. [ ] **Migracja bazy.** `0004`, `store`, `sql/overdue.sql`, `scripts/nightly_balance.py`, `CHANGELOG.md`. Handoff: [`STEP3`](amounts-minor-units.STEP3.md)

R. [ ] **Review i podsumowanie.** Skill `relay-review`, agent `relay-reviewer`, raporty w `review/`. Bez handoffu.

<!-- Wpis po wykonaniu kroku:
1. [x] **<Krok 1>.** Wykonany <RRRR-MM-DD>, handoff: [`STEP1`](<slug>.STEP1.md).
   Zmiany: … Odchylenia: … Decyzje: D… Artefakty: `artifacts/*_step1.*` -->

## Poza zakresem

- Zmiana formatu `events`, `outbox`, konfiguracji — kontrakty (D3).
- Zmiana progów limitów na zależne od waluty, dwóch miejsc w `nightly_balance.py`, reguły deduplikacji — to zmiana zachowania.
- Migracja w dół — powrót przez kopię bazy sprzed `migrate`.
- Nowa walidacja danych wejściowych API — zob. Q3.
