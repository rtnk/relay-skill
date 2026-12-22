"""Dziennik zdarzeń. Wpisów nie zmieniamy — to ślad audytowy."""
import json

from . import store


def record(conn, type_, **data):
    conn.execute("INSERT INTO events (type, data) VALUES (?,?)", (type_, json.dumps(data, sort_keys=True)))


def rebuild(conn):
    """Odtwarza `paid` i status faktur z całej historii zdarzeń."""
    invoices = {i.number: i for i in store.all_invoices(conn)}
    for inv in invoices.values():
        inv.paid = 0.0
    for row in conn.execute("SELECT * FROM events ORDER BY id").fetchall():
        data = json.loads(row["data"])
        if row["type"] == "payment_received":
            inv = invoices[data["invoice"]]
            inv.paid += data["amount"]
    for inv in invoices.values():
        if inv.paid:
            inv.status = "paid" if inv.balance <= 0.005 else "partial"
        store.set_paid(conn, inv)
    conn.commit()
