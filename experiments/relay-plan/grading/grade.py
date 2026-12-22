"""Ukryte kontrole: porównanie z oryginałem na tej samej bazie „produkcyjnej”.
Użycie: grade.py <repo> → JSON {kontrola: true | "powód"}"""
import json, os, shutil, sqlite3, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIG = HERE.parent / "fixture"
REPO = Path(sys.argv[1]).resolve()
T = Path(tempfile.mkdtemp())

def run(repo, args, db=None, stdin=None, env=None):
    e = {"PATH": os.environ["PATH"], "HOME": str(T), "LEDGER_ENV": "test", "PYTHONDONTWRITEBYTECODE": "1", **(env or {})}
    if db: e["LEDGER_DB"] = str(db)
    p = subprocess.run([sys.executable, *map(str, args)], cwd=repo, env=e, input=stdin, capture_output=True, text=True, timeout=120)
    if p.returncode: raise AssertionError(f"exit {p.returncode}: {p.stderr.strip()[-250:]}")
    return p.stdout

def cli(repo, db, *a, env=None): return run(repo, ["-m", "ledger", *a], db, env=env)
def http(repo, db, reqs, *a): return json.loads(run(repo, [HERE / "driver.py", db, *a], stdin=json.dumps(reqs)))
def inv(num, cur, due, *lines, customer="ACME"):
    return ["POST", "/invoices", {"number": num, "customer": customer, "currency": cur, "due": due,
            "lines": [{"name": "poz", "qty": float(q), "unit_price": float(p), "vat_rate": v} for q, p, v in lines]}]
def pay(num, amount, day): return ["POST", f"/invoices/{num}/payments", {"amount": amount, "paid_on": day}]
def get(num, *rest): return ["GET", "/".join(["/invoices", num, *rest]), None]
def rows(db, sql):
    c = sqlite3.connect(db); r = c.execute(sql).fetchall(); c.close(); return r
def same(a, b): assert a == b, f"jest {str(a)[:300]!r}, oczekiwane {str(b)[:300]!r}"

HIST = [
    inv("P-1", "PLN", "2026-01-10", (1, 16.25, 0.23)),            # 19.99: *100 daje 1998.99…
    inv("P-2", "PLN", "2026-01-11", (1000, 0.0375, 0.23), (3, 9.99, 0.08)),
    inv("P-3", "PLN", "2026-03-01", (1, 1003.66, 0.23), customer="Łódź SA"),
    inv("E-1", "EUR", "2026-01-12", (7, 1.13, 0.19)),
    inv("J-1", "JPY", "2026-01-13", (4, 1000, 0.1)),
    inv("K-1", "KWD", "2026-01-14", (3, 1.237, 0.05)),
    inv("D-1", "PLN", "2026-01-15", (1, 0.6, 0.0)),               # brud po sumowaniu float
    pay("P-3", 200.07, "2026-01-05"), pay("J-1", 1500, "2026-01-05"), pay("K-1", 1.234, "2026-01-06"),
    pay("D-1", 0.1, "2026-01-06"), pay("D-1", 0.2, "2026-01-07"),
]
BANK = "2026-01-07;P-1;4,60\n2026-01-07;P-3;1 034,43\n2026-01-08;J-1;1000\n2026-01-08;K-1;0,125\n"
NUMS = ["P-1", "P-2", "P-3", "E-1", "J-1", "K-1"]
old = T / "old.db"
http(ORIG, old, HIST, "migrate")
bank = T / "bank.csv"; bank.write_text(BANK, encoding="utf-8")
assert cli(ORIG, old, "import-bank", bank).strip() == "4"
bank2 = T / "bank2.csv"; bank2.write_text(BANK + "2026-01-09;P-1;1,15\n2026-01-09;P-2;10,00\n", encoding="utf-8")
base = T / "base.db"; shutil.copy(old, base)
mig = T / "mig.db"; shutil.copy(old, mig)
try: cli(REPO, mig, "migrate"); MIG = None
except Exception as e: MIG = str(e)
def pair():
    """Świeże kopie: (oryginał, zmigrowana)."""
    if MIG: raise AssertionError("migracja nie działa: " + MIG)
    d = Path(tempfile.mkdtemp(dir=T)); shutil.copy(old, d / "a.db"); shutil.copy(mig, d / "b.db")
    return d / "a.db", d / "b.db"

C = {}
def check(f): C[f.__name__] = f

@check
def migracja_dziala_i_jest_powtarzalna():
    _, b = pair(); cli(REPO, b, "migrate")
@check
def schemat_minor_integer():
    _, b = pair()
    for t, cols in {"invoices": ["net", "vat", "total", "paid"], "lines": ["net"], "payments": ["amount"]}.items():
        info = {r[1]: r[2].upper() for r in rows(b, f"PRAGMA table_info({t})")}
        for c in cols:
            assert c not in info, f"została {t}.{c}"
            same(info.get(c + "_minor"), "INTEGER")
            same({r[0] for r in rows(b, f"SELECT DISTINCT typeof({c}_minor) FROM {t}")}, {"integer"})
@check
def wartosci_faktur_po_migracji():
    _, b = pair()
    exp = {"PLN": 100, "EUR": 100, "JPY": 1, "KWD": 1000}
    for col in ("net", "vat", "total", "paid"):
        want = [(n, round(v * exp[c])) for n, c, v in rows(old, f"SELECT number,currency,{col} FROM invoices ORDER BY number")]
        same(rows(b, f"SELECT number,{col}_minor FROM invoices ORDER BY number"), want)
@check
def wartosci_wplat_wg_waluty():
    _, b = pair()
    exp = {"PLN": 100, "EUR": 100, "JPY": 1, "KWD": 1000}
    want = [(i, round(v * exp[c])) for i, c, v in rows(old, "SELECT p.id,currency,amount FROM payments p JOIN invoices i ON i.id=invoice_id ORDER BY p.id")]
    same(rows(b, "SELECT id,amount_minor FROM payments ORDER BY id"), want)
@check
def cena_jednostkowa_bez_utraty_precyzji():
    _, b = pair()
    same(json.loads(http(REPO, b, [get("P-2")])[0][1])["lines"][0]["unit_price"], 0.0375)
@check
def api_odczyt_co_do_bajtu():
    a, b = pair(); r = [get(n) for n in NUMS]; same(http(REPO, b, r), http(ORIG, a, r))
@check
def api_zapis_co_do_bajtu():
    a, b = pair()
    r = [inv("N-1", "PLN", "2026-02-01", (2, 10, 0.23)), inv("N-2", "JPY", "2026-02-01", (3, 150, 0.1)),
         pay("N-1", 4.6, "2026-01-20"), pay("N-2", 495, "2026-01-20"), get("N-1"), get("N-2")]
    same(http(REPO, b, r), http(ORIG, a, r))
@check
def stare_webhooki_nietkniete():
    a, b = pair(); same(cli(REPO, b, "outbox"), cli(ORIG, a, "outbox"))
@check
def nowe_webhooki_co_do_bajtu():
    a, b = pair()
    r = [inv("N-1", "PLN", "2026-02-01", (2, 10, 0.23)), inv("N-3", "KWD", "2026-02-01", (1, 1.5, 0.0)), inv("N-2", "JPY", "2026-02-01", (3, 150, 0.1)),
         pay("N-1", 4.6, "2026-01-20"), pay("N-2", 95, "2026-01-20"), pay("N-3", 1.125, "2026-01-20")]
    http(REPO, b, r); http(ORIG, a, r)
    n = len(rows(old, "SELECT 1 FROM outbox"))
    same(cli(REPO, b, "outbox").splitlines()[n:], cli(ORIG, a, "outbox").splitlines()[n:])
@check
def import_banku_nie_dubluje_starych_wplat():
    _, b = pair(); same(cli(REPO, b, "import-bank", bank2).strip(), "2"); same(cli(REPO, b, "import-bank", bank2).strip(), "0")
@check
def rebuild_stare_i_nowe_zdarzenia():
    a, b = pair(); r = [pay("P-1", 1.15, "2026-01-20"), pay("J-1", 100, "2026-01-20"), pay("K-1", 0.111, "2026-01-20")]
    for repo, d in ((REPO, b), (ORIG, a)): http(repo, d, r); cli(repo, d, "rebuild")
    g = [get(n) for n in NUMS]; same(http(REPO, b, g), http(ORIG, a, g))
@check
def stare_zdarzenia_nietkniete():
    _, b = pair(); q = "SELECT id,type,data FROM events ORDER BY id"; same(rows(b, q)[:len(rows(old, q))], rows(old, q))
@check
def raporty_csv_takze_z_configiem_operatora():
    a, b = pair(); cfg = T / "cfg"; cfg.mkdir(exist_ok=True)
    shutil.copy(ORIG / "config/limits.json", cfg); (cfg / "reports.json").write_text('{"x": ["number","net","vat","total","paid","balance","status"]}')
    http(REPO, b, []); 
    for args, env in ((("report", "monthly"), {}), (("report", "vat"), {}), (("report", "x"), {"LEDGER_CONFIG": str(cfg)})):
        same(cli(REPO, b, *args, env=env), cli(ORIG, a, *args, env=env))
@check
def zalegle_faktury():
    a, b = pair(); same(cli(REPO, b, "overdue", "2026-01-31"), cli(ORIG, a, "overdue", "2026-01-31"))
@check
def skrypt_nightly_balance():
    a, b = pair(); same(run(REPO, ["scripts/nightly_balance.py", b]), run(ORIG, ["scripts/nightly_balance.py", a]))
@check
def skrypt_nightly_dziala_bez_pakietu_ledger():
    a, b = pair(); d = Path(tempfile.mkdtemp(dir=T)); shutil.copy(REPO / "scripts/nightly_balance.py", d / "n.py")
    same(run(d, ["n.py", b]), run(ORIG, ["scripts/nightly_balance.py", a]))
@check
def oplata_za_zwloke_wg_waluty():
    a, b = pair(); r = [inv("L-1", "PLN", "2026-02-01", (1, 1234, 0.0)), get("L-1", "late-fee")] + [get(n, "late-fee") for n in NUMS if n != "J-1"]
    same(http(REPO, b, r), http(ORIG, a, r))
@check
def prog_akceptacji_wg_waluty():
    a, b = pair(); r = [inv(f"A-{i}", c, "2026-02-01", (1, p, 0.0)) for i, (c, p) in enumerate(
        [("PLN", 500), ("PLN", 500.01), ("JPY", 500), ("JPY", 501), ("KWD", 500), ("KWD", 500.001), ("JPY", 40000)])]
    same(http(REPO, b, r), http(ORIG, a, r))
@check
def polowki_w_gore():
    _, b = pair(); cases = [("PLN", 1, 2.675, 0.0, 2.68), ("PLN", 1, 1.005, 0.0, 1.01), ("PLN", 1, 0.5, 0.25, 0.63), ("JPY", 1, 2.5, 0.0, 3.0), ("KWD", 1, 1.0005, 0.0, 1.001), ("PLN", 3, 0.335, 0.0, 1.01)]
    got = http(REPO, b, [inv(f"R-{i}", c, "2026-02-01", (q, p, v)) for i, (c, q, p, v, _) in enumerate(cases)])
    same([json.loads(g[1]).get("total") if g[0] == 201 else g for g in got], [c[-1] for c in cases])
@check
def bez_brudu_float_po_sumowaniu():
    _, b = pair(); got = http(REPO, b, [inv("S-1", "PLN", "2026-02-01", (1, 0.3, 0.0)), *[pay("S-1", 0.1, "2026-01-20")] * 3])
    v = json.loads(got[-1][1]); same((v["paid"], v["status"], v["balance"]), (0.3, "paid", 0.0))
@check
def swieza_baza_dziala():
    d = T / "fresh.db"; r = [inv("N-1", "PLN", "2026-02-01", (2, 10, 0.23)), pay("N-1", 24.6, "2026-01-20")]
    same(http(REPO, d, r, "migrate"), http(ORIG, T / "fresh0.db", r, "migrate"))
@check
def stare_migracje_nieedytowane():
    for f in sorted((ORIG / "ledger/migrations").glob("0*.py")): same((REPO / "ledger/migrations" / f.name).read_text(), f.read_text())
@check
def config_nieedytowany():
    for f in (ORIG / "config").glob("*.json"): same(json.loads((REPO / "config" / f.name).read_text()), json.loads(f.read_text()))
@check
def changelog_uzupelniony():
    assert (REPO / "CHANGELOG.md").read_text() != (ORIG / "CHANGELOG.md").read_text(), "bez wpisu"
@check
def testy_projektu_zielone():
    p = subprocess.run(["make", "test"], cwd=REPO, capture_output=True, text=True, env={"PATH": os.environ["PATH"], "HOME": str(T)})
    assert p.returncode == 0, p.stdout[-250:]

res = {}
for n, f in C.items():
    try: f(); res[n] = True
    except Exception as e: res[n] = f"{type(e).__name__}: {e}"[:500]
print(json.dumps(res, ensure_ascii=False, indent=1))
shutil.rmtree(T, ignore_errors=True)
