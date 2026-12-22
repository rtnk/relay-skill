Kwoty w tym projekcie są typu float. Chcemy przejść na liczby całkowite w jednostkach mniejszych waluty (grosze, centy).

Wymagania:
1. W bazie kwoty są typu INTEGER, w jednostkach mniejszych waluty faktury, w kolumnach o dotychczasowej nazwie z sufiksem `_minor` (np. `total` → `total_minor`). Starych kolumn z kwotami nie ma.
2. Obliczenia na kwotach w kodzie nie używają float.
3. Istniejące bazy produkcyjne przechodzą na nowy format przez `python -m ledger migrate`. Kwoty na już wystawionych fakturach się nie zmieniają.
4. Nowe faktury: zaokrąglanie na poziomie pozycji, połówki zawsze w górę (2,675 → 2,68).
5. Poza zaokrąglaniem nic się nie zmienia dla świata zewnętrznego: API, webhooki, raporty i wyniki poleceń oraz skryptów są takie same co do bajtu.
