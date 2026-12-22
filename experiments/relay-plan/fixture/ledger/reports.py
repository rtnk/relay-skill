import csv
import io

from . import settings, store
from .currency import fmt


def render(conn, name):
    """CSV z kolumnami wskazanymi w config/reports.json."""
    columns = settings.load("reports")[name]
    out = io.StringIO()
    w = csv.writer(out, delimiter=";", lineterminator="\n")
    w.writerow(columns)
    for inv in store.all_invoices(conn):
        row = []
        for col in columns:
            value = getattr(inv, col)
            row.append(fmt(value, inv.currency) if isinstance(value, float) else value)
        w.writerow(row)
    return out.getvalue()


def overdue(conn, day):
    sql = (settings.ROOT / "sql" / "overdue.sql").read_text()
    return "".join(
        f"{r['number']} {r['customer']} {fmt(r['missing'], r['currency'])} {r['currency']}\n"
        for r in conn.execute(sql, {"day": day})
    )
