# Handoff: krok 1 — testy kontraktowe na starym kodzie

Handoff: gotowy
Plan: [`money-minor-units.md`](money-minor-units.md) — przeczytaj: Cele, Decyzje, Kolejność prac, Poza zakresem, Środowisko i pułapki, oraz: Co musi zostać zachowane, Weryfikacja.
Poprzednie kroki (tylko w razie potrzeby): (brak)
Artefakty: [`artifacts/`](artifacts/) — wyjściowe bez sufiksu, po kroku K `*_stepK.*`
Skille do załadowania: brak

## Stan repozytorium

- Gałąź: `main` · HEAD: `c938e18` · zapisano: 2026-12-22
- Niezacommitowane: `?? docs/` (pliki tego planu)

## Cel

`make test` sprawdza co do bajtu wszystko, co widać z zewnątrz, na bazie w starym formacie i na nowych fakturach. Oczekiwane wartości pochodzą z uruchomienia obecnego kodu. Kroki 2 i 3 zmieniają kod pod tymi testami, nie zmieniając ich oczekiwań.

Tylko nowe pliki w `tests/`; bez zmian w kodzie produkcyjnym i w `tests/test_ledger.py`.

## Poza zakresem tego kroku

- Nowe zaokrąglanie i funkcje kwot — krok 2.
- Migracja i kolumny `_minor` — krok 3.
- Utrwalanie zachowań, które mają się zmienić (szum float, remisy w `late-fee`) — nigdy; patrz „Czego nie umieszczać”.

## Stan po kroku 0

Kod jest nietknięty, kwoty są typu float/REAL. Zmierzone wyjścia: [`artifacts/probe_base.txt`](artifacts/probe_base.txt); skrypt [`artifacts/probe.py`](artifacts/probe.py) można wykorzystać jako punkt wyjścia.

## Pliki i symbole

- `tests/fixtures/legacy_0003.sql` (nowy): zrzut `iterdump()` bazy utworzonej obecnym kodem.
- `tests/test_contract.py` (nowy).
- `ledger/db.py` → `migrate`: test wczytuje zrzut i woła `migrate`. Dziś to nic nie zmienia, od kroku 3 uruchomi migrację 0004, więc ten sam test sprawdzi oba kroki.
- `ledger/api.py` → `handle`, `ledger/reports.py` → `render`, `overdue`, `ledger/webhooks.py` → `pending`, `ledger/bank_import.py` → `import_file`, `ledger/events.py` → `rebuild`, `scripts/nightly_balance.py`.

Faktury do zrzutu (jedna pozycja; po utworzeniu przez API; `due` 2026-01-10, o ile nie podano):

| Nr | Waluta | qty × unit_price, VAT | Wpłaty | Po co |
|---|---|---|---|---|
| P1 | PLN | 2 × 10, 0.23 | bank 4,60 | zwykła, częściowo opłacona |
| P2 | PLN | 1 × 2.675, 0 | — | historyczne 2.67 ma zostać po migracji |
| P3 | PLN | 1000 × 0.0375, 0.23 | — | cena poniżej grosza; VAT 8.625 zapisany jako 8.62, total 46.12 ma zostać po migracji |
| P6 | PLN | 1 × 10, 0 | API 10.05 | nadpłata, saldo −0.05 |
| P7 | PLN | 1 × 500.01, 0 | — | odsetki powyżej minimum, bez remisu (7.50015 → 7.5) |
| P8 | PLN | 1 × 1300, 0 | bank `1 234,50` | `to_approve`, potem `partial`; klucz deduplikacji |
| P9 | PLN | 1 × 24.6, 0 | API 24.6 | w pełni opłacona |
| J1 | JPY | 1 × 1000, 0.1 | — | wykładnik 0 |
| K1 | KWD | 1 × 1.235, 0 (`due` 2026-12-31) | API 1.23 | tolerancja 5 filsów: `paid` |
| K3 | KWD | 1 × 2.345, 0 | API 2.339 | brakuje 6 filsów: `partial`, na liście zaległych |

## Warunki konieczne

- Porównuj surowy tekst odpowiedzi, nie `json.loads` — `20` i `20.0` muszą być rozróżnione.
- Testy używają tylko publicznych wejść (API, polecenia, `reports`, `webhooks.pending`, skrypt), nigdy nazw kolumn z kwotami ani pól modelu — te znikną w kroku 3.
- Zrzut wykonany na bazowym kodzie i nigdy później nieregenerowany; napisz to w komentarzu w teście.
- Czego nie umieszczać w oczekiwaniach (te wartości zmienią się zgodnie z D6 i Q2): sum wpłat z szumem (0.1 + 0.2), remisów przy `late-fee` (sprawdzaj P3, P7 i P8), faktury KWD z brakiem 5 filsów na liście `overdue` (dlatego K1 ma późny termin), nowych faktur z połówką grosza w netto lub VAT (P2 i P3 tylko w zrzucie; P3 jako nowa faktura da po kroku 2 VAT 8.63).

## Kroki

1. `make test` → 7 zielonych.
2. Utwórz bazę z tabeli wyżej (wpłaty bankowe przez `import_file` z plikiem CSV) i zapisz `tests/fixtures/legacy_0003.sql`. Plik CSV z wpłatami zostaw w `tests/fixtures/`.
3. Testy na zrzucie (po `migrate`), oczekiwane wartości z obecnego kodu:
   - GET każdej faktury, `late-fee` dla P3, P8 (minimum 2.5) i P7 (procent); J1 pomiń, bo 1100 × 1.5% = 16.5 JPY to remis,
   - `report monthly`, `report vat`, `overdue 2026-01-31`, `outbox` (treść i podpisy) — przez `python -m ledger`,
   - `scripts/nightly_balance.py` — przez subprocess,
   - ponowny import tego samego CSV → `0`,
   - `rebuild` nie zmienia `report monthly` ani statusów,
   - tabela `events` ma po `migrate` te same wiersze co zrzut.
4. Testy na nowych fakturach (pusta baza): POST P1 → `"net": 20` w pozycji, a GET → `20.0`; J1 i K1 z wpłatą; wpłata z kwotą jako tekst `"4.6"`; webhook `payment.received` z `"amount":5.0` dla wpłaty `5`; próg `auto_approve_limit`: 500 PLN → `issued`, 500.01 → `to_approve`, 1000 JPY → `to_approve`.
5. Testy z własną konfiguracją: `limits.json` z intami (`{"auto_approve_limit": 500, "late_fee_percent": 2, "late_fee_min": 3}`) → `late-fee` dla P3 to `{"late_fee": 3}`, nie `3.0`; `reports.json` z inną kolejnością kolumn i z `id`, `status`, `balance` (`id` bez miejsc po przecinku).
6. `make test`.

## Weryfikacja

- [ ] `make test` zielone na niezmienionym kodzie produkcyjnym.
- [ ] `git status --short` pokazuje tylko `tests/` i `docs/`.
- [ ] Testy faktycznie wykrywają błędy: tymczasowo zmień w `api._view` netto pozycji na `float(l.net)` → test POST P1 czerwony; cofnij zmianę.
- [ ] Zrzut jest widoczny dla gita: `git check-ignore tests/fixtures/*` nic nie zwraca.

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
