# ledger

Wystawianie faktur i księgowanie wpłat.

    LEDGER_ENV=dev LEDGER_DB=dev.db python -m ledger migrate
    ... python -m ledger report monthly        # CSV wg config/reports.json
    ... python -m ledger overdue 2026-01-31    # zaległe faktury
    ... python -m ledger import-bank plik.csv  # wpłaty z banku
    ... python -m ledger rebuild               # odtworzenie stanu wpłat z dziennika zdarzeń
    ... python -m ledger outbox                # niewysłane webhooki
    python scripts/nightly_balance.py dev.db   # saldo dla księgowości (cron)

API: `ledger.api.handle(conn, method, path, body)` zwraca `(status, tekst JSON)`.
