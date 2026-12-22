# ledger — konwencje

- Python ≥ 3.11, tylko biblioteka standardowa (pytest do testów).
- Testy: `make test`. Gołe `pytest` nie zadziała — konfiguracja wymaga `LEDGER_ENV`.
- Migracje: `ledger/migrations/NNNN_opis.py` z funkcją `up(conn)`. Istniejących migracji nie edytujemy — są już na produkcji.
- Każda zmiana widoczna dla operatora dostaje wpis w `CHANGELOG.md`.
- Pliki w `config/` operatorzy nadpisują własnymi wersjami. Format jest kontraktem.
