"""Webhooki. Odbiorcy weryfikują podpis i porównują treść co do bajtu."""
import hashlib
import hmac
import json

from .settings import WEBHOOK_SECRET


def enqueue(conn, event, inv, **extra):
    payload = {"event": event, "invoice": inv.number, "currency": inv.currency,
               "total": inv.total, "paid": inv.paid, **extra}
    body = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    signature = hmac.new(WEBHOOK_SECRET, body.encode(), hashlib.sha256).hexdigest()
    conn.execute("INSERT INTO outbox (body, signature) VALUES (?,?)", (body, signature))


def pending(conn):
    return [(r["body"], r["signature"]) for r in conn.execute("SELECT * FROM outbox WHERE sent=0 ORDER BY id")]
