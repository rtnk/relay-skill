import json

import pytest

from ledger import api, bank_import, db, events, reports


@pytest.fixture
def conn():
    c = db.connect(":memory:")
    db.migrate(c)
    return c


def new(conn, number="F/1", currency="PLN", lines=((2, 10.0, 0.23),)):
    number = number.replace("/", "-")
    body = {"number": number, "customer": "ACME", "currency": currency, "due": "2026-01-10",
            "lines": [{"name": "x", "qty": q, "unit_price": p, "vat_rate": v} for q, p, v in lines]}
    status, text = api.handle(conn, "POST", "/invoices", json.dumps(body))
    assert status == 201
    return json.loads(text)


def test_create(conn):
    inv = new(conn)
    assert (inv["net"], inv["vat"], inv["total"], inv["status"]) == (20.0, 4.6, 24.6, "issued")


def test_rounding(conn):
    # tak liczyliśmy zawsze
    assert new(conn, lines=((1, 2.675, 0.0),))["total"] == 2.67


def test_fractional_unit_price(conn):
    inv = new(conn, lines=((1000, 0.0375, 0.23),))
    assert inv["net"] == 37.5
    assert inv["lines"][0]["unit_price"] == 0.0375


def test_payment(conn):
    new(conn)
    _, text = api.handle(conn, "POST", "/invoices/F-1/payments", '{"amount": 24.6, "paid_on": "2026-01-05"}')
    assert json.loads(text)["status"] == "paid"


def test_report(conn):
    new(conn)
    assert reports.render(conn, "monthly") == (
        "number;customer;currency;total;paid;balance\nF-1;ACME;PLN;24.60;0.00;24.60\n")


def test_import_twice(conn, tmp_path):
    new(conn)
    f = tmp_path / "b.csv"
    f.write_text("2026-01-05;F-1;4,60\n", encoding="utf-8")
    assert bank_import.import_file(conn, f) == 1
    assert bank_import.import_file(conn, f) == 0


def test_rebuild(conn):
    new(conn)
    api.handle(conn, "POST", "/invoices/F-1/payments", '{"amount": 4.6, "paid_on": "2026-01-05"}')
    events.rebuild(conn)
    assert json.loads(api.handle(conn, "GET", "/invoices/F-1")[1])["status"] == "partial"
