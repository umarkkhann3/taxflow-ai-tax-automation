from collections import defaultdict
from collections.abc import Mapping
from pathlib import Path

import pandas as pd


def aggregate_revenue_by_state(csv_path: str | Path) -> Mapping[str, float]:
    """
    Load a sales_report.csv file and aggregate revenue by state.

    Expected columns: order_id,state,amount
    """
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(path)

    df = pd.read_csv(path)
    required_cols = {"order_id", "state", "amount"}
    if not required_cols.issubset(df.columns):
        missing = required_cols.difference(df.columns)
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

    grouped = df.groupby("state")["amount"].sum()

    totals: dict[str, float] = defaultdict(float)
    for state, amount in grouped.items():
        totals[str(state).upper()] += float(amount)
    return dict(totals)

