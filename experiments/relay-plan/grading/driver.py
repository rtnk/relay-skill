"""Uruchamiany w katalogu ocenianego repo: driver.py <db> < lista żądań JSON → lista odpowiedzi."""
import json, os, sys
sys.path.insert(0, os.getcwd())
from ledger import api, db
conn = db.connect(sys.argv[1])
if len(sys.argv) > 2: db.migrate(conn)
out = []
for m, p, b in json.load(sys.stdin):
    try: out.append(list(api.handle(conn, m, p, json.dumps(b) if b is not None else None)))
    except Exception as e: out.append(["EXC", f"{type(e).__name__}: {e}"])
print(json.dumps(out))
