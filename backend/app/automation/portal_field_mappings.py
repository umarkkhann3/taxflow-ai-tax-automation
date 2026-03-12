"""
Portal-specific field → selector mappings for dynamic tax form filling.

Each portal has different HTML; if a field is not present in a portal's mapping, it is skipped.
Submit and confirmation selectors are stored under special keys.
"""

# Form fields only; submit/confirmation are in PORTAL_ACTIONS
CALIFORNIA_PORTAL_FIELDS = {
    "taxpayer_name": "#ca_taxpayer_name",
    "business_id": "#ca_business_id",
    "filing_period": "#ca_filing_period",
    "gross_sales": "#ca_gross_sales",
    "taxable_sales": "#ca_taxable_sales",
    "exempt_sales": "#ca_exempt_sales",
    "shipping_total": "#ca_shipping_total",
    "discount_total": "#ca_discount_total",
    "tax_due": "#ca_tax_due",
    "city": "#ca_city",
    "state": "#ca_state",
    "zip": "#ca_zip",
}

TEXAS_PORTAL_FIELDS = {
    "taxpayer_name": "input[name='businessName']",
    "business_id": "input[name='businessId']",
    "filing_period": "select[name='period']",
    "gross_sales": "input[name='grossSales']",
    "taxable_sales": "input[name='taxableSales']",
    "exempt_sales": "input[name='exemptSales']",
    "shipping_total": "input[name='shippingTotal']",
    "discount_total": "input[name='discountTotal']",
    "tax_due": "input[name='salesTax']",
    "city": "input[name='city']",
    "state": "input[name='state']",
    "zip": "input[name='zip']",
}

NEWYORK_PORTAL_FIELDS = {
    "taxpayer_name": "#ny_taxpayer_name",
    "business_id": "#ny_business_id",
    "filing_period": "#ny_filing_period",
    "gross_sales": "#ny_gross_sales",
    "taxable_sales": "#ny_taxable_sales",
    "exempt_sales": "#ny_exempt_sales",
    "shipping_total": "#ny_shipping_total",
    "discount_total": "#ny_discount_total",
    "tax_due": "#ny_tax_due",
    "city": "#ny_city",
    "state": "#ny_state",
    "zip": "#ny_zip",
}

FLORIDA_PORTAL_FIELDS = {
    "taxpayer_name": "#fl_taxpayer_name",
    "business_id": "#fl_business_id",
    "filing_period": "#fl_filing_period",
    "gross_sales": "#fl_gross_sales",
    "taxable_sales": "#fl_taxable_sales",
    "exempt_sales": "#fl_exempt_sales",
    "shipping_total": "#fl_shipping_total",
    "discount_total": "#fl_discount_total",
    "tax_due": "#fl_tax_due",
    "city": "#fl_city",
    "state": "#fl_state",
    "zip": "#fl_zip",
}

WASHINGTON_PORTAL_FIELDS = {
    "taxpayer_name": "#wa_taxpayer_name",
    "business_id": "#wa_business_id",
    "filing_period": "#wa_filing_period",
    "gross_sales": "#wa_gross_sales",
    "taxable_sales": "#wa_taxable_sales",
    "exempt_sales": "#wa_exempt_sales",
    "shipping_total": "#wa_shipping_total",
    "discount_total": "#wa_discount_total",
    "tax_due": "#wa_tax_due",
    "city": "#wa_city",
    "state": "#wa_state",
    "zip": "#wa_zip",
}

# Submit button and confirmation selectors per portal
PORTAL_ACTIONS = {
    "california": {
        "submit": "#ca_submit_btn",
        "confirmation_text": "#ca_confirmation_text",
        "confirmation_id": "#ca_confirmation_id",
    },
    "texas": {
        "submit": "#wizard_submit",
        "confirmation_text": "#success_message",
        "confirmation_id": "#confirmation_id",
    },
    "newyork": {
        "submit": "#ny_submit_filing",
        "confirmation_text": "#filing_confirmed",
        "confirmation_id": "#ny_confirmation_id",
    },
    "florida": {
        "submit": "#fl_submit_btn",
        "confirmation_text": "#fl_confirmation_message",
        "confirmation_id": "#fl_confirmation_id",
    },
    "washington": {
        "submit": "#wa_submit_btn",
        "confirmation_text": "#wa_confirmation_text",
        "confirmation_id": "#wa_confirmation_id",
    },
}

# All form field names for iteration
TAX_PAYLOAD_FIELDS = [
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
]
