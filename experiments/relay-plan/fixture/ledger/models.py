from dataclasses import dataclass, field


@dataclass
class Line:
    name: str
    qty: float
    unit_price: float  # cena jednostkowa, bywa dokładniejsza niż grosz (np. 0.0375 zł/kWh)
    vat_rate: float
    net: float = 0.0


@dataclass
class Invoice:
    number: str
    customer: str
    currency: str
    due: str
    lines: list = field(default_factory=list)
    status: str = "draft"
    net: float = 0.0
    vat: float = 0.0
    total: float = 0.0
    paid: float = 0.0
    id: int | None = None

    @property
    def balance(self):
        return round(self.total - self.paid, 3)
