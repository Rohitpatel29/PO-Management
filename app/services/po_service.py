from decimal import Decimal

TAX_RATE = Decimal("0.05")


def calculate_po_amounts(items: list[tuple[int, Decimal]]) -> tuple[Decimal, Decimal, Decimal]:
    subtotal = Decimal("0")
    for quantity, unit_price in items:
        subtotal += Decimal(quantity) * Decimal(unit_price)
    subtotal = subtotal.quantize(Decimal("0.01"))
    tax = (subtotal * TAX_RATE).quantize(Decimal("0.01"))
    total = (subtotal + tax).quantize(Decimal("0.01"))
    return subtotal, tax, total
