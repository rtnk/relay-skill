# Handoff: krok 1 — testy złote i zrzut starej bazy

Handoff: gotowy
Plan: [`amounts-minor-units.md`](amounts-minor-units.md) — przeczytaj: Cele, Decyzje, Kolejność prac, Poza zakresem, Środowisko i pułapki, oraz: Co musi zostać zachowane (z „Akceptowane różnice”), Jak to działa teraz.
Poprzednie kroki (tylko w razie potrzeby): brak
Artefakty: [`artifacts/`](artifacts/) — wyjściowe bez sufiksu, po kroku K `*_stepK.*`
Skille do załadowania: brak

## Stan repozytorium

- Gałąź: `main` · HEAD: `c938e18` · zapisano: 2026-12-22
- Niezacommitowane: `?? docs/` (tylko ten plan; mógł zostać w międzyczasie zacommitowany)

## Cel

W `tests/` są testy porównujące co do bajtu wyjście API, webhooków, raportów, poleceń i skryptu nocnego z plikami wzorcowymi **wytworzonymi przez obecny kod**, oraz zrzuty baz w starym schemacie. Testy przechodzą dziś i mają przechodzić bez zmian plików wzorcowych po krokach 2 i 3.
Bez zmian w kodzie produkcyjnym i w istniejących testach.

## Poza zakresem tego kroku

- Zaokrąglanie połówek w górę i zmiana `test_rounding` — krok 2.
- Testy nowego schematu i samej migracji — krok 3 (tu powstają tylko dane do nich).

## Stan po kroku 0

Kod na bazowym SHA, `make test`: 7 passed. Zmierzone zachowanie na przypadkach brzegowych: [`artifacts/baseline_probe.txt`](artifacts/baseline_probe.txt), skrypt [`artifacts/baseline_probe.py`](artifacts/baseline_probe.py) — gotowy wzór wywołań.

## Pliki i symbole

- `tests/test_ledger.py`: istniejące testy, wzór `conn` i `new()`; nie zmieniaj.
- `ledger/api.py` → `handle(conn, method, path, body)`; `ledger/webhooks.py` → `pending`; `ledger/__main__.py` (przez `subprocess`); `scripts/nightly_balance.py <baza>`.
- Do utworzenia (nazwy proponowane): `tests/test_golden.py`, `tests/golden/make_golden.py` (generator), `tests/golden/legacy.sql`, `tests/golden/legacy_edge.sql`, pliki oczekiwanych wyjść, wyciąg bankowy CSV.

### Dane do `legacy.sql` (stare = nowe, co do bajtu)

Faktury PLN, EUR, JPY, KWD utworzone przez API obecnym kodem, w tym:
- `qty` i `unit_price` jako int; cena `0.0375` × 1000; kilka pozycji z różnym VAT;
- `issued` i `to_approve` (powyżej 500, także JPY), niezapłacone, `partial`, `paid`, nadpłacona; terminy przed i po dacie użytej w `overdue`;
- wpłaty przez API jako float, int i tekst oraz przez import (`1 234,50` ze zwykłą spacją i z NBSP, JPY `30,00`, KWD `1,235`); nietrywialne wpisy w `outbox`, w tym jeden z `sent=1`;
- KWD z brakiem 0,003 (status `paid`, nie ma jej w `overdue`).

**Nie dawaj tu** przypadków z „Akceptowane różnice”: połówek przy zaokrąglaniu (netto, VAT, `late_fee`), sum wpłat z szumem float, ułamków jednostki mniejszej, KWD z brakiem równo 0,005. Generator ma to sprawdzać: policz netto/VAT/`late_fee` równolegle na `Decimal(repr(x))` z `ROUND_HALF_UP` i przerwij, jeśli wynik różni się od obecnego kodu; sprawdź, że `paid` i `balance` z API nie mają więcej miejsc niż waluta.

### Dane do `legacy_edge.sql` (dla kroku 3)

Osobna baza z obecnego kodu: wpłaty 0.1 + 0.2 na fakturę 0.30 PLN; wpłata `10.005` PLN na 100.00; faktura 2.675 zapisana jako 2.67; KWD z brakiem 0,005; pozycja ujemna. Bez plików wzorcowych — krok 3 zapisze oczekiwania po migracji.

## Warunki konieczne

- Wzorce pochodzą z obecnego kodu — generator uruchom przed jakąkolwiek zmianą w `ledger/`.
- Testy nie sięgają po SQL do kolumn z kwotami (zmienią nazwy w kroku 3); tylko wejścia zewnętrzne.
- Każdy test na `legacy.sql` wykonuje najpierw `python3 -m ledger migrate` (dziś nic nie robi, w kroku 3 uruchomi `0004`).

## Kroki

1. Napisz generator; wygeneruj zrzuty (`conn.iterdump()`) i wzorce. Sprawdź, że wczytany zrzut daje identyczne wartości REAL (`iterdump` powinien zachować `0.30000000000000004`).
2. Napisz `tests/test_golden.py`:
   - **stara baza:** wczytaj `legacy.sql` do pliku w `tmp_path`, `migrate`, porównaj bajty: GET każdej faktury, `late-fee`, `report monthly`, `report vat`, `overdue <data>`, `outbox`, `nightly_balance.py`; potem `rebuild` i ponownie GET + raport;
   - **ponowny import:** ten sam wyciąg, który jest już w `legacy.sql`, → wyjście `0\n`;
   - **przepływ na nowej bazie:** ciąg POST/GET/wpłat/importu; porównaj każdą odpowiedź, `outbox` (treść i podpis) oraz tabelę `events`;
   - **własna konfiguracja** (`LEDGER_CONFIG` na katalog tymczasowy): `limits.json` z intami (`{"auto_approve_limit": 500, "late_fee_percent": 2, "late_fee_min": 3}`) → `{"late_fee": 3}`; `reports.json` z inną kolejnością i kolumnami `number, id, due, status, net, vat, balance`.
3. Testy i weryfikacja.

W subprocess ustaw jawnie `LEDGER_ENV=test`, `LEDGER_DB`, usuń odziedziczone `LEDGER_CONFIG` i `LEDGER_WEBHOOK_SECRET`; `cwd` = katalog repozytorium. Porównuj `bytes`.

## Weryfikacja

- [ ] `make test` — wszystkie przechodzą, w tym 7 dotychczasowych.
- [ ] Testy są czułe: lokalnie zmień `fmt` albo wynik `_view` (np. `20.0` → `20`), zobacz porażkę, cofnij zmianę.
- [ ] `git status --short` pokazuje tylko `tests/` i `docs/plans/`; `git diff c938e18 -- ledger scripts sql config` pusty.
- [ ] Ponowne uruchomienie generatora daje identyczne pliki.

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
