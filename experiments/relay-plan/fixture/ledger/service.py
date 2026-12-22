from . import events, pricing, settings, store, webhooks
from .models import Invoice, Line


def create_invoice(conn, data):
    inv = Invoice(data["number"], data["customer"], data["currency"], data["due"],
                  [Line(l["name"], l["qty"], l["unit_price"], l["vat_rate"]) for l in data["lines"]])
    pricing.price(inv)
    limit = settings.load("limits")["auto_approve_limit"]
    inv.status = "issued" if inv.total <= limit else "to_approve"
    store.save_invoice(conn, inv)
    events.record(conn, "invoice_created", invoice=inv.number, total=inv.total)
    webhooks.enqueue(conn, "invoice.created", inv)
    conn.commit()
    return inv


def register_payment(conn, inv, amount, paid_on, dedup_key=None):
    store.add_payment(conn, inv, amount, paid_on, dedup_key)
    inv.paid += amount
    inv.status = "paid" if inv.balance <= 0.005 else "partial"
    store.set_paid(conn, inv)
    events.record(conn, "payment_received", invoice=inv.number, amount=amount, paid_on=paid_on)
    webhooks.enqueue(conn, "payment.received", inv, amount=amount)
    conn.commit()
    return inv
