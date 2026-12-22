from .models import Invoice, Line


def save_invoice(conn, inv):
    cur = conn.execute(
        "INSERT INTO invoices (number, customer, currency, due, status, net, vat, total, paid)"
        " VALUES (?,?,?,?,?,?,?,?,?)",
        (inv.number, inv.customer, inv.currency, inv.due, inv.status, inv.net, inv.vat, inv.total, inv.paid),
    )
    inv.id = cur.lastrowid
    for l in inv.lines:
        conn.execute(
            "INSERT INTO lines (invoice_id, name, qty, unit_price, vat_rate, net) VALUES (?,?,?,?,?,?)",
            (inv.id, l.name, l.qty, l.unit_price, l.vat_rate, l.net),
        )
    return inv


def _load(conn, row):
    lines = [
        Line(r["name"], r["qty"], r["unit_price"], r["vat_rate"], r["net"])
        for r in conn.execute("SELECT * FROM lines WHERE invoice_id=? ORDER BY id", (row["id"],))
    ]
    return Invoice(lines=lines, **{k: row[k] for k in row.keys()})


def get_invoice(conn, number):
    row = conn.execute("SELECT * FROM invoices WHERE number=?", (number,)).fetchone()
    return _load(conn, row) if row else None


def all_invoices(conn):
    return [_load(conn, r) for r in conn.execute("SELECT * FROM invoices ORDER BY number").fetchall()]


def add_payment(conn, inv, amount, paid_on, dedup_key=None):
    conn.execute(
        "INSERT INTO payments (invoice_id, amount, paid_on, dedup_key) VALUES (?,?,?,?)",
        (inv.id, amount, paid_on, dedup_key),
    )


def has_payment(conn, dedup_key):
    return conn.execute("SELECT 1 FROM payments WHERE dedup_key=?", (dedup_key,)).fetchone() is not None


def set_paid(conn, inv):
    conn.execute("UPDATE invoices SET paid=?, status=? WHERE id=?", (inv.paid, inv.status, inv.id))
