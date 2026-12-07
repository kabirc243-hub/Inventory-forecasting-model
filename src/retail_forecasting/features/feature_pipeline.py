from __future__ import annotations

import numpy as np
import pandas as pd


def calendar_features(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["date"] = pd.to_datetime(result["date"])
    result["day_of_week"] = result["date"].dt.dayofweek
    result["day_of_month"] = result["date"].dt.day
    result["week_of_year"] = result["date"].dt.isocalendar().week.astype(int)
    result["month"] = result["date"].dt.month
    result["quarter"] = result["date"].dt.quarter
    result["is_weekend"] = (result["day_of_week"] >= 5).astype(int)
    result["month_start"] = result["date"].dt.is_month_start.astype(int)
    result["month_end"] = result["date"].dt.is_month_end.astype(int)
    result["dow_sin"] = np.sin(2 * np.pi * result["day_of_week"] / 7)
    result["dow_cos"] = np.cos(2 * np.pi * result["day_of_week"] / 7)
    result["month_sin"] = np.sin(2 * np.pi * result["month"] / 12)
    result["month_cos"] = np.cos(2 * np.pi * result["month"] / 12)
    return result


def add_history_features(df: pd.DataFrame) -> pd.DataFrame:
    result = df.sort_values(["retailer_id", "product_id", "date"]).copy()
    result["units_sold"] = result["units_sold"].fillna(0)
    group = result.groupby(["retailer_id", "product_id"], sort=False)["units_sold"]
    for lag in (1, 2, 3, 7, 14, 21, 28, 30, 60):
        result[f"lag_{lag}"] = group.shift(lag)
    for window in (3, 7, 14, 30):
        shifted = group.transform(lambda s: s.shift(1).rolling(window, min_periods=window).mean())
        result[f"rolling_mean_{window}"] = shifted
    shifted = group.transform(lambda s: s.shift(1).rolling(7, min_periods=7).std())
    result["rolling_std_7"] = shifted
    shifted = group.transform(lambda s: s.shift(1).rolling(7, min_periods=7).min())
    result["rolling_min_7"] = shifted
    shifted = group.transform(lambda s: s.shift(1).rolling(7, min_periods=7).max())
    result["rolling_max_7"] = shifted
    result["ewma_7"] = group.transform(
        lambda s: s.shift(1).ewm(alpha=0.25, min_periods=7).mean()
    )
    return calendar_features(result)
