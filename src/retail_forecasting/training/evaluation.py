from __future__ import annotations

import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error


def calculate_metrics(actual: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    mae = mean_absolute_error(actual, predicted)
    rmse = float(np.sqrt(mean_squared_error(actual, predicted)))
    denominator = float(np.abs(actual).sum())
    wape = float(np.abs(actual - predicted).sum() / denominator) if denominator > 0 else float("nan")
    bias = float(np.mean(predicted - actual))
    return {"mae": mae, "rmse": rmse, "wape": wape, "bias": bias}
