"""Saldo należności per waluta — cron księgowości. Celowo bez importu `ledger` (inny host)."""
import sqlite3
import sys

conn = sqlite3.connect(sys.argv[1])
for currency, missing in conn.execute(
    "SELECT currency, SUM(total - paid) FROM invoices WHERE status != 'paid' GROUP BY currency ORDER BY currency"
):
    print(f"{currency};{missing:.2f}")
