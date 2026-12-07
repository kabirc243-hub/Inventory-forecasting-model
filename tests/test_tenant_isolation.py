import pandas as pd
from retail_forecasting.forecasting.predictor import generate_forecast


def test_forecast_only_contains_requested_retailer():
    sales = pd.DataFrame({
        "retailer_id": ["R1"] * 10 + ["R2"] * 10,
        "product_id": ["P1"] * 20,
        "date": list(pd.date_range("2026-01-01", periods=10)) * 2,
        "units_sold": [1.0] * 20,
    })
    products = pd.DataFrame({
        "retailer_id": ["R1", "R2"],
        "product_id": ["P1", "P1"],
        "product_name": ["A", "B"],
    })
    result = generate_forecast(
        sales, "R1", products,
        {"status": "insufficient_data", "method": "insufficient-data", "model": None},
        pd.Timestamp("2026-12-07").date(), 7,
    )
    assert all(row["retailer_id"] == "R1" for row in result["products"])
