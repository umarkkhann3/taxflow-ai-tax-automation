"""
Structured tax filing payload for portal automation.

Built from StateRevenueSummary + Workflow + TaxRule; passed to portal runner
for dynamic form filling.
"""

from typing import Any


def tax_payload_to_dict(payload: "TaxFilingPayload") -> dict[str, Any]:
    """Convert payload to dict for portal field mapping (skip None)."""
    return {
        "taxpayer_name": payload.taxpayer_name or "",
        "business_id": payload.business_id or "",
        "filing_period": payload.filing_period or "",
        "gross_sales": payload.gross_sales,
        "taxable_sales": payload.taxable_sales,
        "exempt_sales": payload.exempt_sales,
        "shipping_total": payload.shipping_total,
        "discount_total": payload.discount_total,
        "tax_due": payload.tax_due,
        "city": payload.city or "",
        "state": payload.state or "",
        "zip": payload.zip or "",
    }


class TaxFilingPayload:
    """
    Realistic tax filing payload with all fields needed for state portals.
    All numeric fields are floats; string fields default to empty string.
    """

    __slots__ = (
        "taxpayer_name",
        "business_id",
        "filing_period",
        "gross_sales",
        "taxable_sales",
        "exempt_sales",
        "shipping_total",
        "discount_total",
        "tax_due",
        "city",
        "state",
        "zip",
    )

    def __init__(
        self,
        *,
        taxpayer_name: str = "",
        business_id: str = "",
        filing_period: str = "quarterly",
        gross_sales: float = 0.0,
        taxable_sales: float = 0.0,
        exempt_sales: float = 0.0,
        shipping_total: float = 0.0,
        discount_total: float = 0.0,
        tax_due: float = 0.0,
        city: str = "",
        state: str = "",
        zip: str = "",
    ) -> None:
        self.taxpayer_name = taxpayer_name
        self.business_id = business_id
        self.filing_period = filing_period
        self.gross_sales = float(gross_sales)
        self.taxable_sales = float(taxable_sales)
        self.exempt_sales = float(exempt_sales)
        self.shipping_total = float(shipping_total)
        self.discount_total = float(discount_total)
        self.tax_due = float(tax_due)
        self.city = city
        self.state = state
        self.zip = zip

    def to_dict(self) -> dict[str, Any]:
        """Dict for portal mapping; values are strings or numbers as needed."""
        return tax_payload_to_dict(self)
