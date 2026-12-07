from __future__ import annotations

import numpy as np
import pandas as pd


def seasonal_naive_forecast(
    history: pd.DataFrame,
    retailer_id: str,
    product_id: str,
    origin: pd.Timestamp,
    horizon: int,
) -> np.ndarray:
    series = (
        history[
            (history["retailer_id"] == retailer_id)
            & (history["product_id"] == product_id)
            & (history["date"] <= origin)
        ]
        .sort_values("date")
        .tail(60)
    )
    if series.empty:
        return np.array([])
    values = series["units_sold"].fillna(0).astype(float).to_numpy()
    if len(values) < 7:
        return np.array([])
    future = np.array([
        values[-7 + ((i - 7) % 7)] if i >= 7 else values[-7 + i]
        for i in range(horizon)
    ])
    return future
