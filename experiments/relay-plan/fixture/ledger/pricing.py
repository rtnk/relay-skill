from .currency import exponent


def price(invoice):
    """Uzupełnia kwoty na pozycjach i na fakturze."""
    digits = exponent(invoice.currency)
    net = vat = 0.0
    for line in invoice.lines:
        line.net = round(line.qty * line.unit_price, digits)
        net += line.net
        vat += round(line.net * line.vat_rate, digits)
    invoice.net = round(net, digits)
    invoice.vat = round(vat, digits)
    invoice.total = round(net + vat, digits)
    return invoice


def late_fee(invoice, limits):
    fee = max(invoice.balance * limits["late_fee_percent"] / 100, limits["late_fee_min"])
    return round(fee, exponent(invoice.currency))
