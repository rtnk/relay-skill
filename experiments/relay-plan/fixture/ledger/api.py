import json

from . import pricing, service, settings, store


def _view(inv):
    return {
        "number": inv.number, "customer": inv.customer, "currency": inv.currency, "due": inv.due,
        "status": inv.status, "net": inv.net, "vat": inv.vat, "total": inv.total, "paid": inv.paid,
        "balance": inv.balance,
        "lines": [{"name": l.name, "qty": l.qty, "unit_price": l.unit_price, "vat_rate": l.vat_rate, "net": l.net}
                  for l in inv.lines],
    }


def handle(conn, method, path, body=None):
    parts = path.strip("/").split("/")
    data = json.loads(body) if body else {}
    if method == "POST" and parts == ["invoices"]:
        return 201, json.dumps(_view(service.create_invoice(conn, data)))
    if parts[0] == "invoices" and len(parts) >= 2:
        inv = store.get_invoice(conn, parts[1])
        if inv is None:
            return 404, json.dumps({"error": "not found"})
        if method == "GET" and len(parts) == 2:
            return 200, json.dumps(_view(inv))
        if method == "GET" and parts[2:] == ["late-fee"]:
            return 200, json.dumps({"late_fee": pricing.late_fee(inv, settings.load("limits"))})
        if method == "POST" and parts[2:] == ["payments"]:
            return 201, json.dumps(_view(service.register_payment(conn, inv, float(data["amount"]), data["paid_on"])))
    return 404, json.dumps({"error": "not found"})
