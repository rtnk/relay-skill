# Handoff: krok 1 — stan wyjściowy: fixture starej bazy i testy golden

Handoff: gotowy
Plan: [`amounts-minor-units.md`](amounts-minor-units.md) — przeczytaj: Cele, Decyzje, Kolejność prac, Poza zakresem, Środowisko i pułapki, oraz: Co musi zostać zachowane, Problemy.
Poprzednie kroki (tylko w razie potrzeby): (brak)
Artefakty: [`artifacts/`](artifacts/) — wyjściowe bez sufiksu, po kroku K `*_stepK.*`
Skille do załadowania: brak

## Stan repozytorium

- Gałąź: `main` · HEAD: `c938e18` · zapisano: 2026-12-22
- Niezacommitowane: `?? docs/` (pliki tego planu)

## Cel

W repozytorium jest zrzut bazy utworzonej przez obecny kod (1.4.0) oraz testy, które porównują co do bajtu wszystkie zewnętrzne wyjścia z zapisanymi plikami. Testy przechodzą na obecnym kodzie i bez żadnej edycji mają przechodzić po krokach 2 i 3.

Zmiany tylko w `tests/` i w katalogu planu. Kod w `ledger/`, `sql/`, `scripts/` oraz `tests/test_ledger.py` bez zmian.

## Poza zakresem tego kroku

- Zmiana zaokrąglania i `test_rounding` — krok 2.
- Migracja `0004` — krok 3.

## Stan po kroku 0

Kod wyjściowy, `make test`: 7 testów zielonych. Obecne testy nie obejmują webhooków, `overdue`, `outbox`, skryptu nocnego, odsetek, JPY, KWD ani migracji istniejących danych.

## Pliki i symbole

- `ledger/api.py` → `handle`: `POST /invoices`, `GET /invoices/<nr>`, `GET /invoices/<nr>/late-fee`, `POST /invoices/<nr>/payments` (`amount`, `paid_on`).
- `ledger/reports.py` → `render` (raporty `monthly` i `vat`), `overdue`.
- `ledger/webhooks.py` → `pending`; `ledger/events.py` → `rebuild`; `ledger/bank_import.py` → `import_file` (wiersz `data;numer;kwota`, np. `2026-01-05;F-1;1 234,50`).
- `ledger/__main__.py` — polecenia CLI; `scripts/nightly_balance.py <plik.db>`.
- `ledger/db.py` → `connect`, `migrate`.
- Nowe: `tests/fixtures/legacy_1_4_0.sql`, `tests/fixtures/bank.csv`, `tests/golden/*`, `tests/test_golden.py`.

## Warunki konieczne

- Golden nie może zawierać wyników, które plan świadomie zmienia. Nie używaj w danych: połówek przy zaokrąglaniu nowych faktur (jedyny wyjątek: faktura 2.67 w fixture, niżej), wpłat dokładniejszych niż jednostka mniejsza, sum wpłat dających szum float (np. 0.1 + 0.2), niedopłaty KWD równej dokładnie 0.005. Sprawdzenie: w plikach golden nie ma liczb z więcej niż 4 miejscami po przecinku ani `-0.0`.
- Fixture musi powstać z niezmienionego kodu `c938e18`.

## Kroki

1. Napisz generator `docs/plans/amounts-minor-units/artifacts/make_legacy_fixture_step1.py`: buduje bazę w pliku tymczasowym przez `api.handle` i `bank_import.import_file`, potem zapisuje `"\n".join(conn.iterdump())`. Trzymamy go w artefaktach, nie w `tests/`, bo po kroku 2 dałby inną bazę. Uruchom z katalogu głównego: `LEDGER_ENV=test PYTHONPATH=. python3 <ścieżka>`.
2. Dane w fixture (terminy tak, by część była zaległa na 2026-02-01, a część nie):
   - PLN: pozycja `1 × 2.675`, VAT 0 → w bazie `2.67` (pilnuje, że nikt nie przelicza starych faktur);
   - PLN: `1000 × 0.0375`, VAT 0.23;
   - PLN: sumy 1.15 i 4.35 (łapią `int(x*100)`);
   - PLN: powyżej 500 → `to_approve`; opłacona w całości; częściowo; nadpłacona; ujemna (`qty` −1);
   - EUR: kilka pozycji z różnymi stawkami VAT;
   - JPY: jedna mała (100) i jedna częściowo opłacona;
   - KWD: 10.004 opłacone 10 → `paid` z saldem 0.004; 10.006 opłacone 10 → `partial`; 1.235 nieopłacona;
   - wpłaty z API i z `bank.csv`, w tym `1 234,50` ze spacją, `5,00` i kwota z twardą spacją (`\u00a0`);
   - w `outbox` część wierszy oznaczona `sent=1`.
3. Napisz `tests/test_golden.py`. Helper odtwarza zrzut do pliku w `tmp_path` przez `executescript`, po czym woła `db.migrate(conn)` — dziś nic nie robi, po kroku 3 uruchomi migrację. Każdy scenariusz składa wynik w tekst i porównuje bajty z plikiem w `tests/golden/`. Tryb zapisu tylko przy zmiennej `UPDATE_GOLDEN=1`.
4. Scenariusze:
   - odczyt: GET każdej faktury; `monthly`; `vat`; `overdue 2026-02-01`; `pending`;
   - odsetki każdej faktury — w osobnym pliku `late_fee.txt` (dotyczy go Q1), razem z małą JPY, dziś `2.0`;
   - CLI podprocesem (`sys.executable -m ledger …`): `migrate` (puste wyjście), `report`, `overdue`, `outbox`, `import-bank`, `rebuild`;
   - skrypt nocny podprocesem;
   - ponowny import `bank.csv` na fixture → `0`;
   - `rebuild`, potem GET wszystkich faktur;
   - zapis: POST nowych faktur w czterech walutach, raz z `qty` i `unit_price` jako float, raz jako int (`lines[].net` wychodzi wtedy `20`, a w GET `20.0`), wpłaty z `amount` jako float, int i tekst (`"2"`), import nowego pliku; zapisz odpowiedzi, nowe wiersze `outbox` z podpisem i nowe `events`;
   - odsetki z konfiguracją `{"auto_approve_limit": 500, "late_fee_percent": 1, "late_fee_min": 3}` przez `monkeypatch` na `settings.CONFIG_DIR` → `{"late_fee": 3}` dla małej faktury.
5. Nie zapisuj w golden zawartości tabel `invoices`, `lines`, `payments` — ich kolumny zmienią się w kroku 3.
6. Uruchom z `UPDATE_GOLDEN=1`, przejrzyj pliki ręcznie, uruchom `make test`.

## Weryfikacja

- [ ] `make test` zielone dwa razy z rzędu bez `UPDATE_GOLDEN`.
- [ ] Testy naprawdę łapią zmianę: chwilowo zmień w `currency.fmt` liczbę miejsc, a potem w `bank_import.dedup_key` tekst kwoty; za każdym razem golden ma paść. Cofnij i sprawdź `git diff --stat -- ledger` → pusto.
- [ ] `git status --short` pokazuje tylko `tests/` i `docs/`; `git check-ignore tests/fixtures/* tests/golden/*` nic nie zwraca.
- [ ] Warunek o danych z „Warunki konieczne” sprawdzony grepem.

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
