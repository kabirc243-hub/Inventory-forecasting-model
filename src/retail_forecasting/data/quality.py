from __future__ import annotations

import pandas as pd


def quality_flags(sales: pd.DataFrame, inventory: pd.DataFrame | None = None) -> pd.DataFrame:
    """Add missing, confirmed-zero, and stockout flags without overwriting observations."""
    result = sales.copy()
    result["sales_recorded"] = result["units_sold"].notna()
    result["confirmed_zero"] = (
        result["sales_recorded"]
        & (result["units_sold"].fillna(0) == 0)
        & (result.get("data_complete", True).fillna(False))
    )
    result["stockout_censored"] = (
        result.get("stockout_indicator", False).fillna(False).astype(bool)
        if "stockout_indicator" in result
        else False
    )
    result["usable_target"] = (
        result["sales_recorded"]
        & ~result["stockout_censored"]
        & result["units_sold"].notna()
    )
    if inventory is not None:
        inv = inventory[["retailer_id", "product_id", "date", "closing_stock", "stockout_indicator"]].copy()
        inv["date"] = pd.to_datetime(inv["date"])
        inv = inv.rename(columns={"stockout_indicator": "stockout_censored"})
        result["date"] = pd.to_datetime(result["date"])
        result = result.merge(
            inv,
            on=["retailer_id", "product_id", "date"],
            how="left",
            suffixes=("", "_inventory"),
        )
        result["stockout_censored"] = (
            result["stockout_censored"].fillna(False).astype(bool)
            | result["stockout_censored_inventory"].fillna(False).astype(bool)
        )
        result["usable_target"] = (
            result["sales_recorded"] & ~result["stockout_censored"] & result["units_sold"].notna()
        )
    return result
