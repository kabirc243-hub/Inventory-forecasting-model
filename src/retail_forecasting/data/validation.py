from __future__ import annotations

import pandas as pd

REQUIRED_SALES_COLUMNS = {
    "retailer_id", "product_id", "date", "units_sold", "units_returned",
    "selling_price", "data_complete",
}


def validate_sales(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Validate schema and preserve invalid observations for explicit review."""
    warnings: list[str] = []
    missing = REQUIRED_SALES_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required sales columns: {sorted(missing)}")
    result = df.copy()
    result["date"] = pd.to_datetime(result["date"], errors="coerce")
    if result["date"].isna().any():
        warnings.append("Some sales rows have invalid dates.")
    if (result["units_sold"] < 0).fillna(False).any():
        warnings.append("Negative units_sold values were found.")
    if (result["units_returned"] < 0).fillna(False).any():
        warnings.append("Negative units_returned values were found.")
    duplicate_count = int(result.duplicated(["retailer_id", "product_id", "date"]).sum())
    if duplicate_count:
        warnings.append(f"{duplicate_count} duplicate retailer/product/date rows detected.")
    result = result[result["units_sold"].isna() | (result["units_sold"] >= 0)].copy()
    return result, warnings


def validate_inventory(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    warnings: list[str] = []
    required = {"retailer_id", "product_id", "date", "opening_stock", "received_qty",
                "closing_stock", "damaged_qty", "reserved_stock"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required inventory columns: {sorted(missing)}")
    result = df.copy()
    result["date"] = pd.to_datetime(result["date"], errors="coerce")
    equation = (
        result["opening_stock"].fillna(0)
        + result["received_qty"].fillna(0)
        - result["damaged_qty"].fillna(0)
        - result["reserved_stock"].fillna(0)
        - result["closing_stock"].fillna(0)
    )
    inconsistent = int((equation.abs() > 1).sum())
    if inconsistent:
        warnings.append(
            f"{inconsistent} inventory rows fail the opening + received - sold - damaged "
            "approximation; returns and reserved-stock adjustments require review."
        )
    return result, warnings
