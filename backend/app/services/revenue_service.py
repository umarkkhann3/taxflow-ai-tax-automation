"""Revenue aggregation from sales report CSV data."""

REQUIRED_COLUMNS = frozenset({"order_id", "state", "amount"})


class RevenueServiceError(Exception):
    """Raised when CSV validation or processing fails."""

    pass


class RevenueService:
    """Load CSV sales data and aggregate revenue by state."""

    @staticmethod
    def load_csv(file_path: str):
        """
        Load CSV from file_path using pandas.
        Ensures required columns exist: order_id, state, amount.
        Raises RevenueServiceError if columns are missing.
        """
        import pandas as pd

        df = pd.read_csv(file_path)
        df.columns = df.columns.str.strip().str.lower()
        missing = REQUIRED_COLUMNS - set(df.columns)
        if missing:
            raise RevenueServiceError(
                f"CSV missing required columns: {sorted(missing)}. "
                f"Required: order_id, state, amount."
            )
        return df

    @staticmethod
    def aggregate_by_state(dataframe) -> dict[str, float]:
        """
        Group by state and sum the amount column.
        Returns a dictionary mapping state code to total amount, e.g. {"CA": 200, "TX": 200}.
        """
        import pandas as pd

        if dataframe.empty:
            return {}
        aggregated = dataframe.groupby("state")["amount"].sum()
        return aggregated.to_dict()
