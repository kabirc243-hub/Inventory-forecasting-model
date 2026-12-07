from __future__ import annotations

from datetime import date, timedelta
import numpy as np
import pandas as pd

from retail_forecasting.features.feature_pipeline import calendar_features
from retail_forecasting.models.baselines import seasonal_naive_forecast
from retail_forecasting.training.trainer import FEATURE_COLUMNS


def generate_forecast(
    sales: pd.DataFrame,
    retailer_id: str,
    products: pd.DataFrame,
    model_info: dict,
    origin: date,
    horizon: int = 30,
) -> dict:
    origin_ts = pd.Timestamp(origin)
    history = sales.copy()
    history["date"] = pd.to_datetime(history["date"])
    retailer_products = products[products["retailer_id"] == retailer_id]
    if retailer_products.empty:
        retailer_products = sales[sales["retailer_id"] == retailer_id][["product_id"]].drop_duplicates()
    method = model_info.get("method", "seasonal-naive")
    model = model_info.get("model")
    status = model_info.get("status", "insufficient_data")
    predictions: list[dict] = []

    for product_row in retailer_products.to_dict("records"):
        product_id = str(product_row["product_id"])
        series = history[
            (history["retailer_id"] == retailer_id)
            & (history["product_id"] == product_id)
            & (history["date"] <= origin_ts)
        ].sort_values("date")
        if len(series) < 7:
            method_for_product = "insufficient-data"
            status_for_product = "insufficient_data"
            values = np.array([])
        elif model is not None and status == "trained":
            values = _model_future_values(series, product_id, retailer_id, model, origin_ts, horizon)
            method_for_product = method
            status_for_product = "ready"
        else:
            values = seasonal_naive_forecast(
                history, retailer_id, product_id, origin_ts, horizon
            )
            method_for_product = "seasonal-naive"
            status_for_product = "baseline_ready" if len(values) else "insufficient_data"
        historical = series["units_sold"].fillna(0).astype(float)
        hist_7 = float(historical.tail(7).mean()) if len(historical) else 0.0
        hist_15 = float(historical.tail(15).mean()) if len(historical) else 0.0
        hist_30 = float(historical.tail(30).mean()) if len(historical) else 0.0
        daily = [
            {
                "date": (origin_ts + timedelta(days=i + 1)).strftime("%Y-%m-%d"),
                "predicted_demand": float(max(0.0, values[i])) if len(values) == horizon else 0.0,
            }
            for i in range(horizon)
        ]
        total_7 = float(sum(v["predicted_demand"] for v in daily[:7]))
        total_15 = float(sum(v["predicted_demand"] for v in daily[:15]))
        total_30 = float(sum(v["predicted_demand"] for v in daily[:30]))
        predictions.append({
            "retailer_id": retailer_id,
            "product_id": product_id,
            "product_name": product_row.get("product_name", product_id),
            "forecast_status": status_for_product,
            "forecast_method": method_for_product,
            "historical_7_day_average": hist_7,
            "historical_15_day_average": hist_15,
            "historical_30_day_average": hist_30,
            "predicted_7_day_total": total_7,
            "predicted_15_day_total": total_15,
            "predicted_30_day_total": total_30,
            "predicted_7_day_average": total_7 / 7,
            "predicted_15_day_average": total_15 / 15,
            "predicted_30_day_average": total_30 / 30,
            "daily_predictions": daily,
            "data_quality_warnings": [] if len(series) >= 60 else [
                "Limited history is available; forecast reliability may be low."
            ],
        })
    return {
        "retailer_id": retailer_id,
        "forecast_origin_date": origin.isoformat(),
        "horizon_days": horizon,
        "forecast_method": method if status == "trained" else "cold-start-baseline",
        "forecast_status": "ready" if predictions and any(p["forecast_status"] != "insufficient_data" for p in predictions) else "insufficient_data",
        "products": predictions,
    }


def _model_future_values(
    series: pd.DataFrame,
    product_id: str,
    retailer_id: str,
    model,
    origin: pd.Timestamp,
    horizon: int,
) -> np.ndarray:
    values = series["units_sold"].fillna(0).astype(float).tolist()
    output: list[float] = []
    for i in range(horizon):
        future_date = origin + pd.Timedelta(days=i + 1)
        history = pd.Series(values)
        row = {
            "lag_1": history.shift(1).iloc[-1] if len(history) else 0,
            "lag_2": history.shift(2).iloc[-1] if len(history) >= 2 else 0,
            "lag_3": history.shift(3).iloc[-1] if len(history) >= 3 else 0,
            "lag_7": history.shift(7).iloc[-1] if len(history) >= 7 else 0,
            "lag_14": history.shift(14).iloc[-1] if len(history) >= 14 else 0,
            "lag_21": history.shift(21).iloc[-1] if len(history) >= 21 else 0,
            "lag_28": history.shift(28).iloc[-1] if len(history) >= 28 else 0,
            "lag_30": history.shift(30).iloc[-1] if len(history) >= 30 else 0,
            "lag_60": history.shift(60).iloc[-1] if len(history) >= 60 else 0,
            "rolling_mean_3": history.tail(3).mean(),
            "rolling_mean_7": history.tail(7).mean(),
            "rolling_mean_14": history.tail(14).mean(),
            "rolling_mean_30": history.tail(30).mean(),
            "rolling_std_7": history.tail(7).std() if len(history) >= 2 else 0,
            "rolling_min_7": history.tail(7).min(),
            "rolling_max_7": history.tail(7).max(),
            "ewma_7": history.ewm(alpha=0.25).mean().iloc[-1],
        }
        calendar = calendar_features(pd.DataFrame({"date": [future_date]})).iloc[0]
        row.update({
            column: calendar[column]
            for column in (
                "day_of_week", "day_of_month", "week_of_year", "month", "quarter",
                "is_weekend", "month_start", "month_end", "dow_sin", "dow_cos",
                "month_sin", "month_cos",
            )
        })
        x = pd.DataFrame([[row[column] for column in FEATURE_COLUMNS]], columns=FEATURE_COLUMNS)
        prediction = float(max(0.0, model.predict(x)[0]))
        output.append(prediction)
        values.append(prediction)
    return np.asarray(output)
