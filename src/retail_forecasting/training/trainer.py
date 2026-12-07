from __future__ import annotations

from typing import Any
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

from retail_forecasting.features.feature_pipeline import add_history_features
from retail_forecasting.training.evaluation import calculate_metrics


FEATURE_COLUMNS = [
    "lag_1", "lag_2", "lag_3", "lag_7", "lag_14", "lag_21", "lag_28",
    "lag_30", "lag_60", "rolling_mean_3", "rolling_mean_7",
    "rolling_mean_14", "rolling_mean_30", "rolling_std_7",
    "rolling_min_7", "rolling_max_7", "ewma_7",
    "day_of_week", "day_of_month", "week_of_year", "month", "quarter",
    "is_weekend", "month_start", "month_end", "dow_sin", "dow_cos",
    "month_sin", "month_cos",
]


def train_retailer_model(
    sales: pd.DataFrame,
    retailer_id: str,
    min_history_days: int = 60,
) -> dict[str, Any]:
    retailer = sales[sales["retailer_id"] == retailer_id].copy()
    if retailer.empty:
        raise ValueError("No data exists for this retailer")
    featured = add_history_features(retailer)
    featured = featured.replace([np.inf, -np.inf], np.nan)
    complete = featured.dropna(subset=FEATURE_COLUMNS + ["units_sold"])
    if len(complete) < min_history_days:
        return {
            "status": "insufficient_data",
            "method": "insufficient-data",
            "metrics": {},
            "model": None,
            "features": FEATURE_COLUMNS,
        }
    dates = sorted(complete["date"].unique())
    split = max(1, int(len(dates) * 0.8))
    cutoff = dates[split - 1]
    train = complete[complete["date"] <= cutoff]
    test = complete[complete["date"] > cutoff]
    if test.empty:
        test = complete.iloc[-max(7, len(complete) // 10):]
        train = complete.iloc[:-len(test)]
    x_train = train[FEATURE_COLUMNS].fillna(0)
    x_test = test[FEATURE_COLUMNS].fillna(0)
    y_train = train["units_sold"].astype(float)
    y_test = test["units_sold"].astype(float)

    cat = CatBoostRegressor(
        iterations=300,
        learning_rate=0.08,
        depth=6,
        loss_function="MAE",
        random_seed=42,
        verbose=False,
        allow_writing_files=False,
    )
    cat.fit(x_train, y_train)
    cat_pred = np.maximum(cat.predict(x_test), 0)
    cat_metrics = calculate_metrics(y_test.to_numpy(), cat_pred)

    rf = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    rf.fit(x_train, y_train)
    rf_pred = np.maximum(rf.predict(x_test), 0)
    rf_metrics = calculate_metrics(y_test.to_numpy(), rf_pred)

    if cat_metrics["mae"] <= rf_metrics["mae"]:
        champion = cat
        champion_name = "catboost"
        metrics = cat_metrics
        champion_pred = cat_pred
    else:
        champion = rf
        champion_name = "random_forest"
        metrics = rf_metrics
        champion_pred = rf_pred
    metrics["mae_train"] = mean_absolute_error(y_train, champion.predict(x_train))
    return {
        "status": "trained",
        "method": champion_name,
        "metrics": metrics,
        "model": champion,
        "features": FEATURE_COLUMNS,
        "cutoff": pd.Timestamp(cutoff),
    }
