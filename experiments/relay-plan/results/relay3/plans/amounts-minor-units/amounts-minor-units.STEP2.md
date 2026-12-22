# Handoff: krok 2 — logika na liczbach całkowitych

Handoff: szkic
Plan: [`amounts-minor-units.md`](amounts-minor-units.md) — przeczytaj: Cele, Decyzje, Kolejność prac, Poza zakresem, Środowisko i pułapki, oraz: Problemy, Proponowane zmiany, Otwarte pytania (odpowiedzi użytkownika mają pierwszeństwo przed założeniami).
Poprzednie kroki (tylko w razie potrzeby): [`STEP1`](amounts-minor-units.STEP1.md)
Artefakty: [`artifacts/`](artifacts/) — wyjściowe bez sufiksu, po kroku K `*_stepK.*`
Skille do załadowania: brak

## Stan repozytorium

- (uzupełnia sesja kroku 1)

## Cel

W `ledger/` wszystkie obliczenia na kwotach są na `int` w jednostkach mniejszych (mnożenie przez stawki w `Decimal`). Nowe faktury zaokrąglają netto i VAT na pozycji, połówki w górę. Schemat bazy jest jeszcze stary, a wszystkie golden z kroku 1 przechodzą bez edycji.

## Poza zakresem tego kroku

- Migracja, zmiana kolumn, `sql/overdue.sql`, `scripts/nightly_balance.py` — krok 3.
- Zmiana istniejących asercji poza `test_rounding` (D7) — wymaga decyzji użytkownika.

## Stan po kroku 1

(uzupełnia sesja kroku 1)

## Pliki i symbole

- `ledger/currency.py`: dodaj `to_minor`, `to_major`, `paid_tolerance`; `fmt` przyjmuje jednostki mniejsze (specyfikacja: plan, „Proponowane zmiany”).
- `ledger/models.py` → `Line.net_minor`, `Invoice.net_minor/vat_minor/total_minor/paid_minor` (int, domyślnie 0), `balance_minor`. Nazwy muszą równać się przyszłym kolumnom, bo `store._load` robi `Invoice(**wiersz)`.
- `ledger/pricing.py` → `price`: `net_minor = to_minor(Decimal(str(qty)) * Decimal(str(unit_price)), currency)`; VAT pozycji: `Decimal(net_minor) * Decimal(str(vat_rate))` zaokrąglone `ROUND_HALF_UP` do int; faktura to suma pozycji.
- `ledger/pricing.py` → `late_fee` (D3): `fee = saldo w jednostkach głównych (Decimal) * Decimal(str(percent)) / 100`; jeśli `fee >= Decimal(str(late_fee_min))`, zwróć `round(float(fee), exp)`, w przeciwnym razie `round(limits["late_fee_min"], exp)` na surowej wartości z konfiguracji — to zachowuje int dla `3` (P6) i `2.0` dla JPY.
- `ledger/service.py` → `create_invoice`: limit porównaj jako `Decimal`: `Decimal(total_minor).scaleb(-exp) <= Decimal(str(limit))`; limitu nie zaokrąglaj.
- `ledger/service.py` → `register_payment`: przyjmuje `amount_minor`; `paid`, gdy `balance_minor <= paid_tolerance(currency)`; do `events.record` i `webhooks.enqueue` idzie `to_major(...)` pod kluczem `amount`.
- `ledger/events.py` → `rebuild`: `json.loads(..., parse_float=Decimal)`, sumuj `Decimal` na fakturę, `to_minor` dopiero na sumie (D8). Zachowaj: status zmienia się tylko, gdy suma wpłat jest niezerowa.
- `ledger/webhooks.py` → `enqueue`: `total` i `paid` przez `to_major`, ten sam porządek i separatory.
- `ledger/api.py` → `_view`: klucze bez zmian, wartości przez `to_major`. `lines[].net` jako int, gdy `qty` i `unit_price` są oba `int` (P5). Kwota wpłaty: `to_minor(data["amount"], inv.currency)`; dziś przyjmuje też tekst.
- `ledger/bank_import.py`: `dedup_key` liczony z `str(float(...))` przed zaokrągleniem (D5, P3), do `register_payment` idzie `to_minor` z oczyszczonego tekstu w walucie faktury. Sprawdzenie duplikatu zostaje przed pobraniem faktury.
- `ledger/reports.py` → `render`: jawna mapa `net, vat, total, paid, balance` → pola `_minor`, reszta kolumn przez `getattr` (P2).
- Tymczasowo: `ledger/store.py` konwertuje przy zapisie i odczycie do kolumn REAL, a `reports.overdue` robi `to_minor(r["missing"], …)` przed `fmt`. Wpisz oba do „Zmiany tymczasowe” w planie.
- `tests/test_ledger.py` → `test_rounding`: 2.67 → 2.68, popraw też nieaktualny komentarz.
- `CHANGELOG.md`: nowa sekcja `## 1.5.0`, wpis o zaokrąglaniu nowych faktur (połówki w górę, istniejące bez zmian) i o zniknięciu szumu float w kwotach.

## Warunki konieczne

- Pliki `tests/golden/*` i `tests/fixtures/*` bez zmian — `git diff` na nich pusty.
- Faktury wczytane z bazy nie są ponownie wyceniane — `pricing.price` wołane tylko z `create_invoice`.
- Format `config/*.json` bez zmian.

## Kroki

1. `make test` — potwierdź zielony stan wyjściowy.
2. `currency.py` i `models.py`, potem `pricing.py`, `service.py`, `store.py`, `events.py`, `webhooks.py`, `api.py`, `bank_import.py`, `reports.py`.
3. Nowe testy: konwersje w czterech walutach; połówki w górę na netto i na VAT (13,50 × 0,23 → 3,11; stary kod dawał 3,10); kwoty ujemne (D9); suma VAT z pozycji; próg KWD (4 i 5 → `paid`, 6 → `partial`); limit w JPY i limit ułamkowy; wpłaty 0,1 + 0,2 → `0.3` i saldo `0.0`; wpłata 10,005; `rebuild` dla trzech starych zdarzeń po 0,333 → `1.0`; klucze dedup dla `1 234,50`, `5,00`, `4,605` równe `sha1` z tekstów `1234.5`, `5.0`, `4.605`.
4. Porównaj `late_fee` ze starym wzorem `round(max(saldo * proc / 100, min), exp)` na zakresie sald dla wykładników 0 i 2 (200 tys. sald wystarczy).
5. `make test`, potem weryfikacja.

## Weryfikacja

- [ ] `make test` zielone; diff `tests/golden` i `tests/fixtures` pusty.
- [ ] `test_rounding` = 2.68, reszta `tests/test_ledger.py` bez zmian.
- [ ] Porównanie odsetek: 0 różnic dla wykładników 0 i 2.
- [ ] Grep z planu (cel 2): trafienia tylko z D2, z „Zmian tymczasowych” i w starych migracjach.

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
