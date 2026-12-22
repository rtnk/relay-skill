"""Pomiar zachowania sprzed zmiany (publiczne wejścia + pliki bazy). Uruchamiać z katalogu głównego repo:
LEDGER_ENV=test LEDGER_DB=/tmp/probe.db python3 docs/plans/money-minor-units/artifacts/probe.py
Baza musi nie istnieć. Wynik na bazowym SHA: probe_base.txt
"""
import os
import sys
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal

sys.path.insert(0, os.getcwd())
from ledger import api, bank_import, db, events, reports, webhooks

path = os.environ["LEDGER_DB"]
c = db.connect(path)
db.migrate(c)


def call(method, url, body=None):
    print(method, url, body or "", "\n   ->", *api.handle(c, method, url, body))


def new(number, currency, qty, price, vat):
    call("POST", "/invoices", '{"number":"%s","customer":"ACME","currency":"%s","due":"2026-01-10","lines":'
         '[{"name":"x","qty":%s,"unit_price":%s,"vat_rate":%s}]}' % (number, currency, qty, price, vat))


def pay(number, amount):
    call("POST", f"/invoices/{number}/payments", '{"amount": %s, "paid_on":"2026-01-05"}' % amount)


new("P1", "PLN", "2", "10", "0.23"); call("GET", "/invoices/P1")
new("P2", "PLN", "1", "2.675", "0.0")
new("P3", "PLN", "1000", "0.0375", "0.23")
new("P4", "PLN", "1", "0.3", "0"); pay("P4", "0.1"); pay("P4", '"0.2"')
new("J1", "JPY", "1", "1000", "0.1"); call("GET", "/invoices/J1"); call("GET", "/invoices/J1/late-fee")
new("J2", "JPY", "1", "100", "0.1"); call("GET", "/invoices/J2/late-fee")
new("K1", "KWD", "1", "1.235", "0"); pay("K1", "1.23")
new("K2", "KWD", "1", "1.245", "0")
new("K3", "KWD", "1", "2.345", "0"); pay("K3", "2.339")
new("P5", "PLN", "1", "169", "0"); call("GET", "/invoices/P5/late-fee")
new("P6", "PLN", "1", "10", "0"); pay("P6", "10.05"); call("GET", "/invoices/P6/late-fee")
new("P7", "PLN", "1", "500.01", "0"); call("GET", "/invoices/P7/late-fee")
new("P8", "PLN", "1", "1300", "0")
with open(path + ".csv", "w", encoding="utf-8") as f:
    f.write("2026-01-05;P8;1 234,50\n2026-01-05;P1;4,60\n")
print("import:", bank_import.import_file(c, path + ".csv"), "ponownie:", bank_import.import_file(c, path + ".csv"))
print("dedup_key:", [r[0] for r in c.execute("SELECT dedup_key FROM payments WHERE dedup_key NOT NULL")])
monthly = reports.render(c, "monthly")
print("--- report monthly\n" + monthly + "--- report vat\n" + reports.render(c, "vat")
      + "--- overdue 2026-01-31\n" + reports.overdue(c, "2026-01-31") + "--- outbox")
for body, signature in webhooks.pending(c):
    print(signature, body)
print("--- events")
for r in c.execute("SELECT type, data FROM events ORDER BY id"):
    print(*r)
events.rebuild(c)
print("rebuild bez zmian w raporcie:", monthly == reports.render(c, "monthly"))

print("--- obliczenia niezależne od kodu ledger")
n = up = even = 0
for m in range(16700, 1000001, 100):
    old = round(m / 100 * 1.5 / 100, 2)
    new_ = Decimal(m) * Decimal("1.5") / 10000
    n += 1
    up += float(new_.quantize(Decimal("0.01"), ROUND_HALF_UP)) != old
    even += float(new_.quantize(Decimal("0.01"), ROUND_HALF_EVEN)) != old
print(f"odsetki, pełne złote 167-10000: {n} sald; inny wynik: half_up {up}, half_even {even}")
print("to_major != round:", sum(round(x / 10**e, e) != x / 10**e for e in (0, 2, 3) for x in range(300000)))
