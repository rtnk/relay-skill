"""Sonda zachowania kodu SPRZED zmiany (bazowy SHA c938e18). Po kroku 2 wyniki będą inne.
Uruchomienie z katalogu repozytorium: python3 docs/plans/amounts-minor-units/artifacts/baseline_probe.py"""
import json, os, pathlib, subprocess, sys, tempfile
os.environ["LEDGER_ENV"] = "test"
sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from ledger import api, bank_import, db, events, pricing, reports, webhooks, store

tmp = pathlib.Path(tempfile.mkdtemp())
path = tmp / "a.db"
c = db.connect(str(path)); db.migrate(c)

def inv(no, cur, lines, due="2026-01-10"):
    b = {"number": no, "customer": "ACME", "currency": cur, "due": due,
         "lines": [{"name": "x", "qty": q, "unit_price": p, "vat_rate": v} for q, p, v in lines]}
    return api.handle(c, "POST", "/invoices", json.dumps(b))[1]
def pay(no, a): return api.handle(c, "POST", f"/invoices/{no}/payments", json.dumps({"amount": a, "paid_on": "2026-01-05"}))[1]
def get(no): return api.handle(c, "GET", f"/invoices/{no}")[1]
def show(t, v): print(f"## {t}\n{v}")

show("INT: qty i unit_price int - POST", inv("INT", "PLN", [(2, 10, 0.23)]))
show("INT: GET", get("INT"))
show("JPY POST", inv("JPY", "JPY", [(3, 100.0, 0.1)]))
show("KWD POST", inv("KWD", "KWD", [(1, 1.235, 0.0)]))
show("KWD wplata 1.230 (brakuje 0.005)", pay("KWD", 1.23))
inv("KWD2", "KWD", [(1, 10.005, 0.0)]); show("KWD2 wplata 10 (brakuje 0.005)", pay("KWD2", 10))
inv("KWD3", "KWD", [(1, 1.235, 0.0)])
inv("NOISE", "PLN", [(1, 0.3, 0.0)]); pay("NOISE", 0.1); show("NOISE wplaty 0.1+0.2", pay("NOISE", 0.2))
inv("SUB", "PLN", [(1, 100.0, 0.0)]); show("SUB wplata 10.005", pay("SUB", "10.005"))
inv("NEG", "PLN", [(-1, 2.675, 0.0)]); show("NEG pozycja -2.675", get("NEG"))
inv("FEE", "PLN", [(1, 167.0, 0.0)]); show("late-fee od 167.00 (1.5% = 2.505)", api.handle(c, "GET", "/invoices/FEE/late-fee")[1])
show("late-fee JPY, minimum 2.5", api.handle(c, "GET", "/invoices/JPY/late-fee")[1])
i = store.get_invoice(c, "INT")
show("late_fee, gdy operator ma late_fee_min jako int 3", json.dumps(pricing.late_fee(i, {"late_fee_percent": 1.5, "late_fee_min": 3})))
f = tmp / "b.csv"; f.write_text("2026-01-05;FEE;1 000,50\n2026-01-06;JPY;30,00\n", encoding="utf-8")
show("import-bank", bank_import.import_file(c, f))
show("dedup_key: tekst kwoty", [str(bank_import.parse_amount(t)) for t in ("1 000,50", "4,60", "30,00", "1,235", "-4,60")])
show("report monthly", reports.render(c, "monthly"))
show("overdue", reports.overdue(c, "2026-02-01"))
show("outbox", "\n".join(b for b, _ in webhooks.pending(c)))
show("events", "\n".join(r["type"] + " " + r["data"] for r in c.execute("SELECT * FROM events ORDER BY id")))
c.close()
show("nightly_balance", subprocess.run([sys.executable, str(ROOT / "scripts/nightly_balance.py"), str(path)], capture_output=True, text=True).stdout)
# atomowosc migracji: czy blad w polowie DDL cofa sie sam?
c = db.connect(":memory:"); c.execute("CREATE TABLE t (a)"); show("in_transaction po samym DDL", c.in_transaction)
