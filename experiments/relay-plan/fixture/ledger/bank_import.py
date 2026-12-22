"""Wyciąg z banku: `data;numer faktury;kwota` z kwotą w zapisie polskim, np. `1 234,50`.

Bank przysyła nakładające się wyciągi, więc te same wpłaty przychodzą wielokrotnie.
"""
import csv
import hashlib

from . import service, store


def parse_amount(text):
    return float(text.replace("\u00a0", "").replace(" ", "").replace(",", "."))


def dedup_key(number, amount, paid_on):
    return hashlib.sha1(f"{number}|{amount}|{paid_on}".encode()).hexdigest()


def import_file(conn, path):
    added = 0
    with open(path, encoding="utf-8", newline="") as f:
        for paid_on, number, text in csv.reader(f, delimiter=";"):
            amount = parse_amount(text)
            key = dedup_key(number, amount, paid_on)
            if store.has_payment(conn, key):
                continue
            service.register_payment(conn, store.get_invoice(conn, number), amount, paid_on, key)
            added += 1
    return added
