def calculate_tax_due(revenue: float, tax_rate_percent: float) -> float:
    """
    Deterministic tax calculation.

    Example: revenue=200, tax_rate_percent=7.25 -> 14.5
    """
    if revenue < 0:
        raise ValueError("Revenue must be non-negative")
    if tax_rate_percent < 0:
        raise ValueError("Tax rate must be non-negative")

    tax_due = revenue * (tax_rate_percent / 100.0)
    # Round to 2 decimal places for currency representation
    return round(tax_due, 2)

