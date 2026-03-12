"""
Revenue aggregation from e-commerce sales report CSV.

Schema: order_id, order_date, customer_id, customer_name, product_category, sku,
quantity, unit_price, discount, shipping_amount, taxable_amount,
destination_city, destination_state, destination_zip, country, marketplace, payment_method.

Calculates: gross_revenue = quantity * unit_price, net_revenue = gross - discount,
taxable_revenue = taxable_amount. Aggregates by destination_state.
"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = frozenset({
    "order_id",
    "order_date",
    "customer_id",
    "customer_name",
    "product_category",
    "sku",
    "quantity",
    "unit_price",
    "discount",
    "shipping_amount",
    "taxable_amount",
    "destination_city",
    "destination_state",
    "destination_zip",
    "country",
    "marketplace",
    "payment_method",
})

OPTIONAL_NUMERIC_DEFAULTS = {
    "quantity": 1,
    "unit_price": 0.0,
    "discount": 0.0,
    "shipping_amount": 0.0,
    "taxable_amount": 0.0,
}


class RevenueAggregationError(Exception):
    """Raised when CSV validation or aggregation fails."""

    pass


def load_and_validate_csv(file_path: str) -> pd.DataFrame:
    """
    Load CSV and normalize column names. Validate required columns exist.
    """
    df = pd.read_csv(file_path)
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"\s+", "_", regex=True)
    )
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise RevenueAggregationError(
            f"CSV missing required columns: {sorted(missing)}. "
            f"Required: {sorted(REQUIRED_COLUMNS)}."
        )
    return df


def _to_numeric(series: pd.Series, default: float = 0.0) -> pd.Series:
    """Coerce to numeric, invalid -> default."""
    return pd.to_numeric(series, errors="coerce").fillna(default)


def aggregate_by_state(dataframe: pd.DataFrame) -> list[dict[str, Any]]:
    """
    Compute per-state aggregates from the e-commerce schema.

    - gross_revenue = quantity * unit_price (per row, then sum)
    - net_revenue = gross_revenue - discount
    - taxable_revenue = taxable_amount (use as-is per row, then sum)

    Returns list of dicts with keys: state, total_orders, gross_revenue,
    taxable_revenue, shipping_total, discount_total.
    """
    if dataframe.empty:
        return []

    df = dataframe.copy()
    # Coerce numerics
    for col in ["quantity", "unit_price", "discount", "shipping_amount", "taxable_amount"]:
        if col in df.columns:
            df[col] = _to_numeric(df[col], OPTIONAL_NUMERIC_DEFAULTS.get(col, 0.0))

    df["gross_revenue"] = df["quantity"] * df["unit_price"]
    df["net_revenue"] = df["gross_revenue"] - df["discount"]
    # taxable_revenue we use from taxable_amount column (already per row)

    state_col = "destination_state"
    if state_col not in df.columns:
        raise RevenueAggregationError("Column destination_state is required.")

    agg = df.groupby(df[state_col].astype(str).str.strip().str.upper()).agg(
        total_orders=("order_id", "nunique"),
        gross_revenue=("gross_revenue", "sum"),
        taxable_revenue=("taxable_amount", "sum"),
        shipping_total=("shipping_amount", "sum"),
        discount_total=("discount", "sum"),
    ).reset_index()
    agg.columns = ["state", "total_orders", "gross_revenue", "taxable_revenue", "shipping_total", "discount_total"]

    # Totals (for response)
    result = agg.to_dict("records")
    for r in result:
        r["total_orders"] = int(r["total_orders"])
        r["gross_revenue"] = float(r["gross_revenue"])
        r["taxable_revenue"] = float(r["taxable_revenue"])
        r["shipping_total"] = float(r["shipping_total"])
        r["discount_total"] = float(r["discount_total"])
    return result


def get_report_totals(dataframe: pd.DataFrame) -> dict[str, float]:
    """
    Return total_orders, total_taxable_revenue, total_shipping, total_discounts
    for the whole report (not per state).
    """
    if dataframe.empty:
        return {
            "total_orders": 0,
            "total_taxable_revenue": 0.0,
            "total_shipping": 0.0,
            "total_discounts": 0.0,
        }

    df = dataframe.copy()
    for col in ["quantity", "unit_price", "discount", "shipping_amount", "taxable_amount"]:
        if col in df.columns:
            df[col] = _to_numeric(df[col], OPTIONAL_NUMERIC_DEFAULTS.get(col, 0.0))

    df["gross_revenue"] = df["quantity"] * df["unit_price"]
    return {
        "total_orders": int(df["order_id"].nunique()),
        "total_taxable_revenue": float(df["taxable_amount"].sum()),
        "total_shipping": float(df["shipping_amount"].sum()),
        "total_discounts": float(df["discount"].sum()),
    }
