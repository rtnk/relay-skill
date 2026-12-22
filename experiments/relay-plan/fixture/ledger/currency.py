EXPONENTS = {"PLN": 2, "EUR": 2, "JPY": 0, "KWD": 3}


def exponent(currency):
    return EXPONENTS[currency]


def fmt(amount, currency):
    return f"{amount:.{exponent(currency)}f}"
